import boto3

session = boto3.Session(profile_name='limonlab', region_name='eu-north-1')
client = session.client('autoscaling')

def trigger_instance_refresh(asg_name):
    response = client.start_instance_refresh(
        AutoScalingGroupName=asg_name,
        Preferences={
            'MinHealthyPercentage': 50
        }
    )
    return response['InstanceRefreshId']
if __name__ == '__main__':
    asg_name = 'ec2-docker-platform-asg'
    refresh_id = trigger_instance_refresh(asg_name)
    print(f"Instance refresh started: {refresh_id}")