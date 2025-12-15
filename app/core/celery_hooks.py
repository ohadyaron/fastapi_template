# app/core/celery_hooks.py
from app.core.config import settings

# Skip all AWS/Celery initialization in test environment
if settings.ENVIRONMENT not in ["test", "local"]:
    # Only use SNS notifications in production/staging
    import json

    import boto3
    from celery.signals import task_postrun

    sns_client = boto3.client("sns", region_name=settings.AWS_REGION)

    @task_postrun.connect
    def on_task_complete(task_id, task, args, kwargs, retval, state, **_):
        """
        Publish a notification to an SNS topic after a task finishes.
        """
        if state == "SUCCESS":
            message = {"task_name": task.name, "task_id": task_id, "result": retval}

            # Publish to a dedicated 'TASK_COMPLETED' SNS Topic
            sns_client.publish(
                TopicArn=settings.TASK_COMPLETED_SNS_ARN,
                Message=json.dumps(message),
                Subject=f"Task {task.name} COMPLETED",
            )
