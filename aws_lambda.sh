# Give the Lambda execution role a name in AWS_LAMBDA_ROLE_NAME

AWS_LAMBDA_ROLE_NAME=aipath_labs_lambda_role

aws iam create-role --role-name $AWS_LAMBDA_ROLE_NAME --assume-role-policy-document '{"Version": "2012-10-17","Statement": [{ "Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}'
aws iam attach-role-policy --role-name $AWS_LAMBDA_ROLE_NAME --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam attach-role-policy --role-name $AWS_LAMBDA_ROLE_NAME --policy-arn arn:aws:iam::aws:policy/AWSXRayDaemonWriteAccess

ENV=stage
AWS_LAMBDA_FUNC_NAME="aipathlabs-func"
REPO=aipathlabsrepo
TAG=v3

aws lambda create-function \
    --function-name $AWS_LAMBDA_FUNC_NAME \
    --package-type Image \
    --code ImageUri=$AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$REPO:$TAG \
    --role $(aws iam get-role --role-name $AWS_LAMBDA_ROLE_NAME --query 'Role.Arn' --output text)

echo "END"    