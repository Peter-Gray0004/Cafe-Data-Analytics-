$bucketName = "your-lambda-code-bucket"         # Replace with actual bucket
$zipKey = "lambda/csv-etl.zip"                  # Key to your zipped code
$stackName = "lambda-etl-stack"

aws cloudformation deploy `
  --template-file "week-2/cloudformation/etl-lambda.yml" `
  --stack-name $stackName `
  --capabilities CAPABILITY_NAMED_IAM `
  --parameter-overrides `
    LambdaS3Bucket=$bucketName `
    LambdaS3Key=$zipKey `
  --region eu-west-1 `
  --profile de-course
