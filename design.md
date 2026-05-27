# this file goal is defining:

1 The function and scope of each lambda function (user_service, job_fetcher, job_matcher) 
# Job Fetcher
The Job Fetcher function is to fetch jobs and grants from external websites (JSearch, USAJobs.gov, Grants.gov). It connects to the corresponding job/grant API, pulls down the raw JSON listings and returns them to the Job Matcher

# Job Matcher
 loads the raw JSON files retrieved by the Job Fetcher and performs the following tasks. It starts with normalizing the jobs and storing metadata (title, description, source). Then it computes vector embeddings using the Hybridretriver, where we see the users’ resume as the Queries questions

# User Service 
The User Service manages the user accounts and preferences. It is in charge of creating users, storing the passwords, checking credentials during the login and fetching and updating the user preferences. The frontend does not talk directly to this service, it goes to through the api.py endpoints, which delegate to this service

# The structure of dynamoDb User Table
{
  "email": "name@example.com",
  "password_hash": "...", 
  "default_title": "data scientist",
  "default_location": "Los Angeles, CA",
  "remote_pref": "Yes",
  "role": "user/admin",
  "created_at": "2025-12-14",
  "updated_at": "2025-12-14"
}

# Dataflow
<p align="center">
  <img src="assets/ingestion.png" alt="Ingestion Architecture" width="700">
</p>


