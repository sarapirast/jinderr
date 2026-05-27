# Jinder

This is our final project for EE-547 applied cloud computing

**Group 4 **

**Team Members:**

- Leonardo J Robles, lroblesa@usc.edu
- Ray Zhao, rzhao339@usc.edu
- Sara Pirasteh, pirasteh@usc.edu



**FYI:**

- The core part of the Job Matcher, the retrieval, is located under service/job_matcher/src/
- The frontend2/ is our final used version 



# Demo credentials
- user: leo@test.com / test001
- admin: leo3@test.com / test001



# How to run

**Our Service is Running on "http://52.53.171.170:8000/" **

- Using "git clone URL" method to pull entire repo on your local device

- Run "cd /path/to/Jinder" in terminal

- Run "pip install -r requirements.txt" and 

  "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121" in the terminal

- Run "uvicorn services.api:app --host 0.0.0.0 --port 8000" to startup the Jinder service, or if you preffer make Jinder running after log out, run "nohup uvicorn services.api:app --host 0.0.0.0 --port 8000 &" instead, you also probably need to run "pkill uvicorn" to stop the service if you pick the nohup option

