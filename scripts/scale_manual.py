import boto3

session = boto3.Session(profile_name='limonlab', region_name='eu-north-1')
client = session.client('autoscaling')

def set_desired_capacity(asg_name, desired):
    client.set_desired_capacity(
        AutoScalingGroupName=asg_name,
        DesiredCapacity=desired
    )
    print(f"Desired capacity set to {desired} for {asg_name}")

if __name__ == '__main__':
    asg_name = 'ec2-docker-platform-asg'
    set_desired_capacity(asg_name, 2)