IMAGE=aipathlabsaws
docker build --platform linux/amd64 -t $IMAGE:latest  .
# Create a timestamp tag

TAG=sep8v5_summarization_fix
AWS_ACCOUNT=$(aws sts get-caller-identity --query 'Account' --output text)
AWS_REGION=$(aws ec2 describe-availability-zones --query 'AvailabilityZones[0].RegionName' --output text)
AWS_REGION_US_WEST_2="us-west-2"


REPO=aipathlabsrepo
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com
aws ecr get-login-password --region $AWS_REGION_US_WEST_2 | docker login --username AWS --password-stdin $AWS_ACCOUNT.dkr.ecr.$AWS_REGION_US_WEST_2.amazonaws.com

# Tag the image
REPO=aipathlabsrepo
docker tag $IMAGE:latest $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$REPO:$TAG
docker push $AWS_ACCOUNT.dkr.ecr.$AWS_REGION.amazonaws.com/$REPO:$TAG

docker tag $IMAGE:latest $AWS_ACCOUNT.dkr.ecr.$AWS_REGION_US_WEST_2.amazonaws.com/$REPO:$TAG
docker push $AWS_ACCOUNT.dkr.ecr.$AWS_REGION_US_WEST_2.amazonaws.com/$REPO:$TAG