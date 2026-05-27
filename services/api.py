import json
import os
import boto3
import tempfile
import logging

from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime, timezone
from fastapi import FastAPI, UploadFile, File, HTTPException

from services.job_matcher.job_matcher import JobMatcher
from services.user_service.user_service import UserService
from services.job_fetcher.job_fetcher import fetch_jsearch, fetch_usajobs, fetch_grants
from dotenv import load_dotenv

####################### new imports -leo
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware  
######################  end new imports

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# fixed seg fault caused by macos
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

BUCKET = os.environ.get("S3_BUCKET_NAME")
PREFIX = os.environ.get("S3_KEY_PREFIX", "raw_data/")

s3 = boto3.client("s3")
app = FastAPI(title="Jinder API")

################## update leo ######################
# Path to frontend2 folder (relative to this api.py file)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod, restrict to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

# Serve static files (JS, CSS, images) from /static
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static",
)

# Serve index.html at "/"
@app.get("/", include_in_schema=False)
async def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


######################   end update   ######################

job_matcher: Optional[JobMatcher] = None
user_service= UserService()


def _get_s3_key(prefix: str):
    response = s3.list_objects_v2(Bucket=BUCKET, Prefix=f"{PREFIX}{prefix}_")
    if "Contents" not in response:
        return None
    files = sorted(response["Contents"], key=lambda x: x["LastModified"], reverse=True)
    return files[0]["Key"] if files else None


def _load_json_from_bucket(key: str):
    response = s3.get_object(Bucket=BUCKET, Key=key)
    return json.loads(response["Body"].read().decode("utf-8"))


def _is_bucket_empty():
    for prefix in ["jsearch", "usajobs", "grants"]:
        if _get_s3_key(prefix):
            return False
    return True

def _fetch_and_upload_to_bucket():
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    jsearch_data: dict[str, Any] = {}
    usajobs_data: dict[str, Any] = {}
    grants_data: dict[str, Any] = {}

    jsearch_key: str = ""
    usajobs_key: str = ""
    grants_key: str = ""

    def upload_json(s3, key, data):
        s3.put_object(Bucket=BUCKET, Key=key, Body=json.dumps(data), ContentType="application/json")
        logger.info(f"Uploaded s3://{BUCKET}/{key}")

    # loading raw data from job_fetcher
    try:
        logger.info("Fetching JSearch jobs...")
        jsearch_data = fetch_jsearch()
    except Exception as e:
        logger.error(f"Failed to fetch JSearch jobs: {e}")

    try:
        logger.info("Fetching USAJOBS jobs...")
        usajobs_data = fetch_usajobs()
    except Exception as e:
        logger.error(f"Failed to fetch USAJOBS jobs: {e}")

    try:
        logger.info("Fetching Grants jobs...")
        grants_data = fetch_grants()
    except Exception as e:
        logger.error(f"Failed to fetch Grants jobs: {e}")

    # initialize keys
    if jsearch_data:
        jsearch_key = f"{PREFIX}jsearch_{timestamp}.json"
    else:
        logger.warning("No JSearch data found")

    if usajobs_data:
        usajobs_key = f"{PREFIX}usajobs_{timestamp}.json"
    else:
        logger.warning("No USAJOBS data found")

    if grants_data:
        grants_key = f"{PREFIX}grants_{timestamp}.json"
    else:
        logger.warning("No Grants data found")

    # uploading to bucket
    if jsearch_data and jsearch_key:
        upload_json(s3, jsearch_key, jsearch_data)

    if usajobs_data and usajobs_key:
        upload_json(s3, usajobs_key, usajobs_data)

    if grants_data and grants_key:
        upload_json(s3, grants_key, grants_data)

    logger.info("All the job.json uploaded to S3")


@app.on_event("startup")
def startup():
    global job_matcher
    job_matcher = JobMatcher()

    if _is_bucket_empty():
        logger.info("No data in S3, fetching from APIs...")
        _fetch_and_upload_to_bucket()

    for source in ["jsearch", "usajobs", "grants"]:
        key = _get_s3_key(source)
        if key:
            data = _load_json_from_bucket(key)
            job_matcher.load_jobs_from_dict(data, source=source)
            logger.info(f"Loaded {key}")

    job_matcher.generate_embeddings()

    logger.info("Startup complete.")
    logger.info(f"Total number of {len(job_matcher.jobs_metadata)} jobs loaded")

@app.get("/healthcheck")
def healthcheck():
    global job_matcher
    return {
        "status": "ok",
        "jobs_loaded": len(job_matcher.jobs_metadata) if job_matcher else 0
    }

@app.post("/match")
async def match_job(file: UploadFile = File(...), top_k: int = 10):
    global job_matcher
    if job_matcher is None:
        raise HTTPException(status_code=503, detail="Job Matcher not initialized.")
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF.")

    # loading pdf file
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save uploaded file: {e}")

    try:
        resume = job_matcher.parse_from_resume(tmp_path)
        resume_content = resume["full_text"]

        match_results = job_matcher.match_job(resume_content, top_k=top_k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to match job: {e}")

    return {"match_results": match_results}

class loginreq(BaseModel):
    email: str
    password: str

@app.post("/login")
async def login(body: loginreq):
    email = body.email.strip()
    password = body.password
    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password are required.")
    user = user_service.check_credentials(email, password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    return {"user": user}

class registerreq(BaseModel):
    email:str
    password:str
    default_title: Optional[str] = None
    default_location: Optional[str] = None
    remote_pref: Optional[str] = None

@app.post("/register")
async def register(body: registerreq):
    email = body.email.strip().lower()
    password = body.password
    if not email or not password:
        raise HTTPException(status_code=400, detail="Name, email and password required.")
    if user_service.get_user(email):
        raise HTTPException(status_code=400, detail="Email already registered.")
    try:
        user = user_service.create_user(
            email=email,
            password=password,
            default_title=body.default_title,
            default_location=body.default_location,
            remote_pref=body.remote_pref)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create user: {e}")
    return {"user": user}

class updateuserreq(BaseModel):
    email: str
    default_title: Optional[str] = None
    default_location: Optional[str] = None
    remote_pref: Optional[str] = None

@app.get("/profile")
async def get_profile(email: str):
    user = user_service.get_user(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    user.pop("password_hash", None)
    return {"user": user}
@app.post("/profile")
async def update_profile(body: updateuserreq):
    updated_user = user_service.update_preferences(
        email=body.email,
        default_title=body.default_title,
        default_location=body.default_location,
        remote_pref=body.remote_pref)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found.")
    updated_user.pop("password_hash", None)
    return {"user": updated_user}
