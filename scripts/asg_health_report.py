import boto3

session = boto3.Session(profile_name='limonlab', region_name='eu-north-1')
client = session.client('autoscaling')

def get_asg_health(asg_name):
    response = client.describe_auto_scaling_groups(
        AutoScalingGroupNames=[asg_name]
    )
    instances = response['AutoScalingGroups'][0]['Instances']
    return instances

def print_health_report(instances):
    print(f"{'Instance ID':<20} {'AZ':<15} {'State':<15} {'Health':<10}")
    print("-" * 60)
    for instance in instances:
        print(f"{instance['InstanceId']:<20} {instance['AvailabilityZone']:<15} {instance['LifecycleState']:<15} {instance['HealthStatus']:<10}")

if __name__ == '__main__':
    asg_name = 'ec2-docker-platform-asg'
    instances = get_asg_health(asg_name)
    print_health_report(instances)