$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $true

$Team_Name = "c0ff33-and-a-byt3"        
$stackName = "c0ff33-and-a-byt3-etl-stack"
$profile_name = "de-course"

$deployment_bucket = "${Team_Name}-deployment-bucket"

Write-Output "Deploying"

aws cloudformation deploy `
  --template-file "etl-bucket.yml" `
  --stack-name $stackName `
  --capabilities CAPABILITY_NAMED_IAM `
  --parameter-overrides `
    TeamName="$Team_Name" `
  --region eu-west-1 `
  --profile de-course


if (-not $SKIP_PIP_INSTALL){
  Write-Output "Installing requirements"
  
  py -m pip install `
    --platform manylinux2014_x86_64 `
    --target ./lambdaCode `
    --implementation cp `
    --only-binary=:all: `
    --upgrade -r requirements.txt
}

Write-Output "Packaging $deployment_bucket"

aws cloudformation package `
  --template-file etl-lambda.yml `
  --s3-bucket $deployment_bucket `
  --output-template-file packaged-etl-lambda.yml `
  --profile $profile_name


Write-Output "Deploying"

aws cloudformation deploy `
  --stack-name "$Team_Name-etl-stack" `
  --template-file packaged-etl-lambda.yml `
  --region eu-west-1 `
  --capabilities CAPABILITY_IAM `
  --profile $profile_name `
  --parameter-overrides `
    TeamName=$Team_Name

Write-Output "Done"