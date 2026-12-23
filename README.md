# CloudVault — standalone AWS S3 practical

## AWS setup
1. Sign into https://console.aws.amazon.com/ using your AWS account.
2. Search S3 > Create bucket > General purpose. Choose a globally unique name and Mumbai (ap-south-1). Keep ACLs disabled, Block all public access enabled, SSE-S3 encryption. Create bucket.
3. Open bucket > Upload > Add files > choose sample files > Upload. Optionally create a folder first.
4. Select a file > Object actions > Share with a presigned URL > choose expiry > Create > test in incognito.
5. In IAM > Policies > Create policy > JSON, paste iam-policy.json after replacing both REPLACE_BUCKET occurrences with your bucket name. Name the policy CloudVaultS3.
6. IAM > Users > Create user (s3-app-user) > attach CloudVaultS3 policy directly. Do not use root credentials. Prefer temporary credentials if available. For this local lab, open the IAM user > Security credentials > Create access key > Local code, then save credentials privately.

## Windows PowerShell
Extract the ZIP to C:\CloudVault (app.py must be directly inside that folder), then open PowerShell:
```powershell
cd C:\CloudVault
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Replace placeholder access key, secret and bucket name. Match the actual region. Save and close Notepad. Never share .env. For temporary credentials also set AWS_SESSION_TOKEN.
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe app.py
```
Open http://127.0.0.1:5000. Enter a username and select up to five files, then upload. Refresh the S3 console to see username/file keys. Enter username and View files to list files. Set expiry in seconds (60 to 86400), generate a link, and test it in an incognito browser before and after expiration. Temporary AWS credentials may expire sooner than the selected duration.

## Cleanup
Stop the local app with Ctrl+C. In EC2 > Instances, select only an instance you no longer need, back up necessary data, then Instance state > Terminate (delete) instance. Check unused EBS volumes, snapshots and public IPs. No EC2 is required for this local application. Delete unneeded S3 objects/bucket and deactivate/delete the lab access key after use. AWS charges may apply.

## Limitations and testing
Local college demonstration only; usernames are not authenticated. Anyone with access to the app can enter another username. Do not expose the server publicly or upload sensitive files. Existing objects with identical keys can be overwritten. Maximum total HTTP request size is 50 MiB. Multiple uploads are not atomic. The mock tests cover upload, count validation, listing and URL generation. Python syntax checked; mock tests could not be executed in the build environment because Flask was unavailable and package installation was blocked by network access. Live AWS integration not tested. Run the included tests on your laptop after installing requirements.
