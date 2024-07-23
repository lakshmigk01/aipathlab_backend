IMAGE=aipathlabsaws
docker build --platform linux/amd64 -t $IMAGE:latest  .
# Create a timestamp tag
TAG=v6_feature_streaming
AWS_ACCOUNT=$(aws sts get-caller-identity --query 'Account' --output text)
AWS_REGION=$(aws ec2 describe-availability-zones --query 'AvailabilityZones[0].RegionName' --output text)

# Tag the image
REPO=aipathlabsrepo
docker tag $IMAGE:latest $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$REPO:$TAG
docker push $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$REPO:$TAG
