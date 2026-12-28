# Serverless resume site

A resume served from S3 through CloudFront, with a visit counter on API Gateway, Lambda and DynamoDB. Terraform defines the infrastructure and GitHub Actions deploys every push to `main`.

```
Browser -> CloudFront -> S3 (private)                        the page
Browser -> CloudFront -> API Gateway -> Lambda -> DynamoDB   /api/visits
```

| Folder | What it holds |
|---|---|
| `site/` | The page, styles and counter script |
| `api/` | Lambda function and its tests |
| `bootstrap/` | One-time setup: state bucket, GitHub login, IAM roles |
| `infra/` | Everything the pipeline deploys |

## Set it up

You need an AWS account and a GitHub account. Set a small AWS Budgets alert first.

### 1. Create the repo without triggering a deploy

Create an empty GitHub repo named `cloud-resume`. Don't push yet: the first deploy needs steps 2 and 3.

### 2. Run the bootstrap in AWS CloudShell

Sign in to AWS as an admin user (not root), open CloudShell, and upload `bootstrap/main.tf` with Actions > Upload file. Then:

```bash
export TF_DATA_DIR=/tmp/tfdata        # CloudShell's home folder is too small for the AWS provider
curl -sLo /tmp/tf.zip https://releases.hashicorp.com/terraform/1.17.3/terraform_1.17.3_linux_amd64.zip
unzip -o /tmp/tf.zip terraform -d /tmp
mkdir -p ~/bootstrap && mv ~/main.tf ~/bootstrap/ && cd ~/bootstrap

OWNER=your-github-username
REPO=cloud-resume
```

Get the two numeric IDs. For a public repo:

```bash
SUBJECT=$(curl -s https://api.github.com/repos/$OWNER/$REPO \
  | jq -r '"repo:\(.owner.login)@\(.owner.id)/\(.name)@\(.id)"')
echo "$SUBJECT"     # repo:you@1234567/cloud-resume@987654321
```

For a private repo, run `gh api repos/OWNER/REPO --jq '.owner.id, .id'` on your own machine and set `SUBJECT` by hand.

```bash
/tmp/terraform init
/tmp/terraform apply -var "github_subject=$SUBJECT"
```

If it says the OIDC provider already exists, add `-var create_oidc_provider=false`.

GitHub adds these IDs to the login token for repos created after 15 July 2026. For an older repo, use `repo:OWNER/REPO` with no IDs.

### 3. Add three repository variables

In GitHub: Settings > Secrets and variables > Actions > **Variables** tab. Copy the values from the bootstrap output:

- `AWS_ROLE_ARN`
- `AWS_REGION`
- `TF_STATE_BUCKET`

They aren't secrets. No AWS key is stored anywhere.

### 4. Push

```bash
git init -b main
git add .
git commit -m "Serverless resume site"
git remote add origin https://github.com/YOUR-USERNAME/cloud-resume.git
git push -u origin main
```

The first run takes several minutes because CloudFront has to roll out. The URL appears in the run summary.

## If something fails

| Message | Cause |
|---|---|
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | `github_subject` doesn't match the repo. Recheck the IDs and rerun the bootstrap. |
| `Input required and not supplied: aws-region` | The values were added as secrets instead of variables. |
| Account must be verified before adding CloudFront resources | New AWS account. Open a support case with AWS. |
| `AccessDenied` on another action | The deploy role is missing it. Add it to `bootstrap/main.tf` and rerun the bootstrap. |

## Talking points for interviews

- **No stored AWS keys.** GitHub gets short-lived credentials through OIDC, for the `main` branch of this repo only.
- **The pipeline can't change IAM.** Roles live in `bootstrap/`, so a bad commit can't give itself more access.
- **The bucket is private.** CloudFront reads it through origin access control.
- **No CORS.** The API sits on the same domain as the page, under `/api/*`.
- **The count is atomic.** DynamoDB `ADD` avoids losing visits when two people arrive together.
- **Known limit.** It counts browser sessions, not unique people, and anyone can call the API. Throttling limits the cost, not the accuracy.

## Remove it

Destroy `infra` first, then `bootstrap`:

```bash
terraform -chdir=infra init -backend-config="bucket=STATE_BUCKET" -backend-config="region=ap-south-1"
terraform -chdir=infra destroy
```

Then empty the state bucket (all versions) in the S3 console and run `/tmp/terraform destroy -var "github_subject=$SUBJECT"` in `~/bootstrap`. CloudShell keeps that folder for 120 days after your last session, so download `terraform.tfstate` if you want to keep it longer.
