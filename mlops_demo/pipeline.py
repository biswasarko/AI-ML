from kfp import dsl
from google_cloud_pipeline_components.v1.custom_job import CustomContainerTrainingJobRunOp
from google_cloud_pipeline_components.v1.endpoint import EndpointCreateOp, ModelDeployOp
from google_cloud_pipeline_components.v1.model import ModelUploadOp


@dsl.pipeline(
    name="fraud-detection-pipeline",
    pipeline_root="gs://mlops-demo/pipeline-root"
)

def pipeline(project: str):

    image = "asia-south1-docker.pkg.dev/PROJECT/mlops/fraud-trainer:latest"

    train1 = CustomContainerTrainingJobRunOp(
        project=project,
        location="asia-south1",
        display_name="train-model-1",
        container_uri=image,
        args=[
            "--max_depth", "5",
            "--learning_rate", "0.1",
            "--n_estimators", "100"
        ]
    )

    train2 = CustomContainerTrainingJobRunOp(
        project=project,
        location="asia-south1",
        display_name="train-model-2",
        container_uri=image,
        args=[
            "--max_depth", "7",
            "--learning_rate", "0.05",
            "--n_estimators", "200"
        ]
    )

    train3 = CustomContainerTrainingJobRunOp(
        project=project,
        location="asia-south1",
        display_name="train-model-3",
        container_uri=image,
        args=[
            "--max_depth", "3",
            "--learning_rate", "0.2",
            "--n_estimators", "50"
        ]
    )

    upload = ModelUploadOp(
        project=project,
        location="asia-south1",
        display_name="fraud-model",
        artifact_uri=train1.outputs["model"],
        serving_container_image_uri=
        "us-docker.pkg.dev/vertex-ai/prediction/sklearn-cpu.1-3:latest"
    )

    endpoint = EndpointCreateOp(
        project=project,
        location="asia-south1",
        display_name="fraud-endpoint"
    )

    deploy = ModelDeployOp(
        endpoint=endpoint.outputs["endpoint"],
        model=upload.outputs["model"],
        deployed_model_display_name="fraud-model"
    )
