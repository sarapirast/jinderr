import os

from services.job_matcher.job_matcher import JobMatcher


# fixed seg fault caused by macos
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")


def main():
    matcher = JobMatcher()

    json_files = [
        "sample_data/jsearch_example.json",
        "sample_data/usajobs_example.json",
        "sample_data/grants_example.json",
    ]

    for file in json_files:
        if not os.path.exists(file):
            print(f"[WARNING] Missing jobs file: {file}")
            continue
        print(f"[INFO] Loading jobs from {file} ...")
        matcher.load_jobs_from_json(file)

    matcher.generate_embeddings()

    resume_pdf = "sample_data/tommy_trojan_resume.pdf"
    if not os.path.exists(resume_pdf):
        raise FileNotFoundError(f"Resume PDF not found: {resume_pdf}")

    resume_info = matcher.parse_from_resume(resume_pdf)
    resume_text = resume_info["full_text"]
    print(f"[INFO] Resume text length: {len(resume_text)} tokens")

    # run the matching process
    matches = matcher.match_job(resume_text, top_k=5)

    print("\n-The Top 5 matches results")
    if not matches:
        print("No matches...")
        return

    for i, m in enumerate(matches, start=1):
        title = m.get("title") or "<no title>"
        company = m.get("company") or "<no company>"
        location = m.get("location") or "<no location>"
        score = float(m.get("match_score", 0.0))
        print(f"{i}. [{score:.3f}] {title} — {company} ({location})")


if __name__ == "__main__":
    main()
