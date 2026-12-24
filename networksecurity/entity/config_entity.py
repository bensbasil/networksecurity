from datetime import datetime
import os

from networksecurity.constant import training_pipeline

print(training_pipeline.PIPELINE_NAME)
print(training_pipeline.ARTIFACT_DIR)


class TrainingPipelineConfig:
    def __init__(self, timestamp=None):
        if timestamp is None:
            timestamp = datetime.now()

        timestamp = timestamp.strftime("%m_%d_%Y_%H_%M_%S")

        self.pipeline_name = training_pipeline.PIPELINE_NAME
        self.artifact_name = training_pipeline.ARTIFACT_DIR
        self.artifact_dir = os.path.join(
            self.artifact_name, timestamp
        )
        self.timestamp: str = timestamp


class DataIngestionConfig:
    def __init__(
        self,
        training_pipeline_config: TrainingPipelineConfig
    ):
        self.data_ingestion_dir: str = os.path.join(
            training_pipeline_config.artifact_dir,
            training_pipeline.DATA_INGESTION_DIR_NAME
        )

        self.feature_store_file_path: str = os.path.join(
            self.data_ingestion_dir,
            training_pipeline.DATA_INGESTION_FEATURE_STORE_DIR,
            training_pipeline.FILE_NAME
        )

        self.training_file_path: str = os.path.join(
            self.data_ingestion_dir,
            training_pipeline.DATA_INGESTION_INGESTION_DIR,
            training_pipeline.TRAIN_FILE_NAME
        )

        self.testing_file_path: str = os.path.join(
            self.data_ingestion_dir,
            training_pipeline.DATA_INGESTION_INGESTION_DIR,
            training_pipeline.TEST_FILE_NAME
        )

        self.train_test_split_ratio: float = (
            training_pipeline.DATA_INGESTION_TRAIN_TEST_SPLIT_RATIO
        )

        self.collection_name: str = (
            training_pipeline.DATA_INGESTION_COLLECTION_NAME
        )

        self.database_name: str = (
            training_pipeline.DATA_INGESTION_DATABASE_NAME
        )

        self.data_source: str = os.getenv("DATA_SOURCE", "csv").strip().lower()
        self.dataset_path: str = os.path.abspath(
            os.getenv(
                "DATASET_PATH",
                os.path.join("Network_Data", training_pipeline.FILE_NAME),
            )
        )
        self.databricks_catalog: str = os.getenv(
            "DATABRICKS_CATALOG", ""
        ).strip()
        self.databricks_schema: str = os.getenv(
            "DATABRICKS_SCHEMA", ""
        ).strip()
        self.databricks_table: str = os.getenv(
            "DATABRICKS_TABLE", ""
        ).strip()


class DataValidationConfig:
    def __init__(
        self,
        training_pipeline_config: TrainingPipelineConfig
    ):
        self.data_validation_dir: str = os.path.join(
            training_pipeline_config.artifact_dir,
            training_pipeline.DATA_VALIDATION_DIR_NAME
        )

        self.valid_data_dir: str = os.path.join(
            self.data_validation_dir,
            training_pipeline.DATA_VALIDATION_VALID_DIR,
            
        )

        self.invalid_data_dir: str = os.path.join(
            self.data_validation_dir,
            training_pipeline.DATA_VALIDATION_INVALID_DIR,
            
        )

        self.valid_train_file_path: str = os.path.join(
            self.valid_data_dir,
            
            training_pipeline.TRAIN_FILE_NAME
        )

        
        self.valid_test_file_path: str = os.path.join(
            self.valid_data_dir,
            training_pipeline.TEST_FILE_NAME
        )

        self.invalid_test_file_path: str = os.path.join(
            self.invalid_data_dir,
            training_pipeline.TEST_FILE_NAME
        )

        
        self.invalid_train_file_path: str = os.path.join(
            self.invalid_data_dir,    
            training_pipeline.TRAIN_FILE_NAME
        )


        self.drift_report_file_path: str = os.path.join(
            self.data_validation_dir,
            training_pipeline.DATA_VALIDATION_DRIFT_REPORT_DIR,
            training_pipeline.DATA_VALIDATION_DRIFT_REPORT_FILE_NAME,
        )



class DataTransformationConfig:
    def __init__(
        self,
        training_pipeline_config: TrainingPipelineConfig
    ):
        self.data_transformation_dir = os.path.join(
            training_pipeline_config.artifact_dir,
            training_pipeline.DATA_TRANSFORMATION_DIR_NAME
        )

        self.transformed_data_dir = os.path.join(
            self.data_transformation_dir,
            training_pipeline.DATA_TRANSFORMATION_TRANSFORMED_DATA_DIR
        )

        self.transformed_train_file_path = os.path.join(
            self.transformed_data_dir,
            training_pipeline.TRAIN_FILE_NAME.replace(".csv", ".npy")
        )

        self.transformed_test_file_path = os.path.join(
            self.transformed_data_dir,
            training_pipeline.TEST_FILE_NAME.replace(".csv", ".npy")
        )

        self.transformed_object_file_path = os.path.join(
            self.data_transformation_dir,
            training_pipeline.PREPROCESSING_OBJECT_FILE_NAME
        )

class ModelTrainerConfig:
    def __init__(self,training_pipeline_config:TrainingPipelineConfig):
        self.model_trainer_dir: str=os.path.join(
            training_pipeline_config.artifact_dir,training_pipeline.MODEL_TRAINER_DIR_NAME
        )
        self.trained_model_file_path: str=os.path.join(
            self.model_trainer_dir, training_pipeline.MODEL_TRAINER_TRAINED_MODEL_DIR,
            training_pipeline.MODEL_TRAINER_TRAINED_MODEL_NAME
        )        
        self.expected_accuracy: float=training_pipeline.MODEL_TRAINER_EXPECTED_SCORE
        self.overfitting_underfitting_threshold=training_pipeline.MODEL_TRAINER_OVER_FITTING_UNDER_FITTING_THRESHOLD



"""
Data Validation related constant start with DATA_VALIDATION VAR NAME
"""

DATA_VALIDATION_DIR_NAME: str="data_validation"
DATA_VALIDATION_VALID_DIR: str="validated"
DATA_VALIDATION_INVALID_DIR: str="invalid"
DATA_VALIDATION_DRIFT_REPORT_DIR: str="drift_report"
DATA_VALIDATION_DRIFT_REPORT_FILE_NAME: str="report.yaml"

MODEL_TRAINER_DIR_NAME: str = "model_trainer"
MODEL_TRAINER_TRAINED_MODEL_DIR: str="trained_model"
MODEL_TRAINER_TRAINED_MODEL_NAME: str="model.pkl"
MODEL_TRAINER_EXPECTED_SCORE: float="0.6"
MODEL_TRAINER_OVER_FITTING_UNDERFITTING_THRESHOLD: float=0.05
