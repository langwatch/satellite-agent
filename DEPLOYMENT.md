# Deploying InField Agent to AWS Lambda

This guide walks through deploying the InField Agent as a serverless function on AWS Lambda using the official Strands Agents Lambda Layer.

## Why Lambda?

- **Short-lived agent** — single-turn Q&A completes in seconds
- **Pay per use** — zero cost when idle
- **No infrastructure** — no servers to manage
- **Official support** — Strands provides a pre-built Lambda Layer

## Architecture

```
Client → API Gateway → Lambda (InField Agent) → OpenAI API
                            ↓
                   Knowledge Base (embedded)
```

The knowledge base is bundled inside the Lambda package. The LLM inference runs on OpenAI's servers — Lambda only orchestrates the agent loop.

## Prerequisites

- AWS CLI configured with credentials
- Python 3.10–3.13
- Node.js (for CDK, if using infrastructure-as-code)
- An OpenAI API key

## Option A: Manual Deployment (ZIP)

### 1. Create the Lambda handler

Create `lambda_handler.py` in the project root:

```python
import os
from strands import Agent
from strands.models.openai import OpenAIModel

from prompts import SYSTEM_PROMPT_ADV
from tools import search_knowledge_base_tool

agent = Agent(
    model=OpenAIModel(
        model_id=os.environ.get("MODEL_ID", "gpt-5-mini"),
    ),
    system_prompt=SYSTEM_PROMPT_ADV,
    tools=[search_knowledge_base_tool],
)


def handler(event, _context):
    prompt = event.get("prompt", "")
    if not prompt:
        return {"statusCode": 400, "body": "Missing 'prompt' in request"}

    result = agent(prompt)
    return {
        "statusCode": 200,
        "body": result.message["content"][-1]["text"],
    }
```

### 2. Package your code

```bash
# Create a clean packaging directory
mkdir -p packaging

# Install dependencies for Lambda's architecture
pip install -r requirements.txt \
  --python-version 3.12 \
  --platform manylinux2014_aarch64 \
  --target ./packaging/dependencies \
  --only-binary=:all:

# Zip the dependencies layer
cd packaging/dependencies
zip -r ../dependencies.zip .
cd ../..

# Zip the application code
zip -r packaging/app.zip \
  lambda_handler.py \
  main.py \
  prompts.py \
  tools.py \
  knowledge_base/
```

### 3. Create the Lambda function

```bash
# Create the dependencies layer
aws lambda publish-layer-version \
  --layer-name infield-agent-deps \
  --zip-file fileb://packaging/dependencies.zip \
  --compatible-runtimes python3.12

# Attach the Strands Agents official layer (check region and version)
# ARN pattern: arn:aws:lambda:{region}:856699698935:layer:strands-agents-py312-aarch64:{version}

# Create the function
aws lambda create-function \
  --function-name infield-agent \
  --runtime python3.12 \
  --handler lambda_handler.handler \
  --zip-file fileb://packaging/app.zip \
  --architectures arm64 \
  --memory-size 256 \
  --timeout 30 \
  --layers \
    "arn:aws:lambda:us-east-1:856699698935:layer:strands-agents-py312-aarch64:1" \
    "arn:aws:lambda:us-east-1:YOUR_ACCOUNT:layer:infield-agent-deps:1" \
  --environment "Variables={OPENAI_API_KEY=your-key,MODEL_ID=gpt-5-mini}" \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role
```

> **Important:** Store `OPENAI_API_KEY` in AWS Secrets Manager or SSM Parameter Store for production use — not as a plain environment variable.

### 4. Add an API Gateway trigger

```bash
# Create a REST API
aws apigateway create-rest-api \
  --name infield-agent-api \
  --endpoint-configuration types=REGIONAL

# Then configure a POST method pointing to your Lambda function.
# See: https://docs.aws.amazon.com/apigateway/latest/developerguide/getting-started.html
```

### 5. Test it

```bash
aws lambda invoke \
  --function-name infield-agent \
  --payload '{"prompt": "How do I calibrate the wind direction?"}' \
  response.json

cat response.json
```

## Option B: Using the Strands Lambda Layer Only

If your dependencies fit within the official Strands layer (base SDK + openai extra), you can skip the custom dependencies layer:

```bash
aws lambda create-function \
  --function-name infield-agent \
  --runtime python3.12 \
  --handler lambda_handler.handler \
  --zip-file fileb://packaging/app.zip \
  --architectures arm64 \
  --memory-size 256 \
  --timeout 30 \
  --layers "arn:aws:lambda:us-east-1:856699698935:layer:strands-agents-py312-aarch64:1" \
  --environment "Variables={OPENAI_API_KEY=your-key}" \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role
```

> **Note:** The official layer includes the base `strands-agents` package. You may still need a custom layer for `python-dotenv` or other extras. Test locally first.

## Option C: Container Image Deployment

For packages exceeding the 250 MB layer limit, use a container image (up to 10 GB).

### Dockerfile

```dockerfile
FROM public.ecr.aws/lambda/python:3.12-arm64

COPY requirements.txt .
RUN pip install -r requirements.txt --target "${LAMBDA_TASK_ROOT}"

COPY lambda_handler.py prompts.py tools.py ${LAMBDA_TASK_ROOT}/
COPY knowledge_base/ ${LAMBDA_TASK_ROOT}/knowledge_base/

CMD ["lambda_handler.handler"]
```

### Build and deploy

```bash
# Build
docker build --platform linux/arm64 -t infield-agent .

# Tag and push to ECR
aws ecr create-repository --repository-name infield-agent
docker tag infield-agent:latest YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/infield-agent:latest
aws ecr get-login-password | docker login --username AWS --password-stdin YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/infield-agent:latest

# Create function from container image
aws lambda create-function \
  --function-name infield-agent \
  --package-type Image \
  --code ImageUri=YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/infield-agent:latest \
  --architectures arm64 \
  --memory-size 256 \
  --timeout 30 \
  --environment "Variables={OPENAI_API_KEY=your-key}" \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role
```

## Configuration Reference

| Environment Variable | Description | Default |
|---|---|---|
| `OPENAI_API_KEY` | OpenAI API key | required |
| `MODEL_ID` | OpenAI model to use | `gpt-5-mini` |

## Lambda Settings

| Setting | Recommended Value | Why |
|---|---|---|
| Architecture | `arm64` | Lower cost, matches official layer |
| Memory | `256 MB` | Inference runs on OpenAI, not Lambda |
| Timeout | `30 seconds` | Single-turn agent completes in <15s |
| Runtime | `python3.12` | Stable, SnapStart-eligible |

## Production Checklist

- [ ] Store API keys in Secrets Manager or SSM Parameter Store
- [ ] Enable CloudWatch logging
- [ ] Set up API Gateway with authentication (API key, Cognito, or IAM)
- [ ] Configure reserved/provisioned concurrency if needed
- [ ] Enable Lambda SnapStart (Python 3.12+) to reduce cold starts
- [ ] Set up CloudWatch alarms on error rate and duration
- [ ] Consider Lambda Durable Functions for future multi-step agent workflows

## When to Outgrow Lambda

Move to **Fargate** when:
- You need response **streaming** (token-by-token output)
- Agent workflows grow to **multi-step chains** exceeding 15 minutes
- You add **multi-turn conversations** with long-lived sessions
- You need **persistent MCP connections**

See the [Strands Fargate deployment guide](https://strandsagents.com/docs/user-guide/deploy/deploy_to_aws_fargate/) for that path.

## References

- [Strands Agents Lambda Deployment Guide](https://strandsagents.com/docs/user-guide/deploy/deploy_to_aws_lambda/)
- [AWS Sample: strands-agent-on-lambda](https://github.com/aws-samples/sample-serverless-mcp-servers/tree/main/strands-agent-on-lambda)
- [Strands Agents SDK](https://github.com/strands-agents/sdk-python)
- [Lambda Quotas](https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html)
