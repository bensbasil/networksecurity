from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging

from networksecurity.entity.config_entity import DataIngestionConfig
from networksecurity.entity.artifact_entity import DataIngestionArtifact

import os
import sys
import pymongo
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from dotenv import load_dotenv

load_dotenv()


class DataIngestion:

    def __init__(self, data_ingestion_config: DataIngestionConfig):
        try:
            self.data_ingestion_config = data_ingestion_config

            if self.data_ingestion_config.data_source not in {
                "csv",
                "databricks",
                "mongodb",
            }:
                raise ValueError(
                    "DATA_SOURCE must be one of: csv, databricks, mongodb"
                )

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e

    def export_csv_as_dataframe(self) -> pd.DataFrame:
        try:
            dataset_path = self.data_ingestion_config.dataset_path
            if not os.path.isfile(dataset_path):
                raise FileNotFoundError(
                    f"Dataset file does not exist: {dataset_path}"
                )
            return pd.read_csv(dataset_path)
        except Exception as e:
            raise NetworkSecurityException(e, sys) from e

    def export_collection_as_dataframe(self):
        try:
            database_name = self.data_ingestion_config.database_name
            collection_name = self.data_ingestion_config.collection_name
            mongo_db_url = os.getenv("MONGO_DB_URL")
            if not mongo_db_url:
                raise ValueError("MONGO_DB_URL is missing for mongodb ingestion")

            mongo_client = pymongo.MongoClient(mongo_db_url)

            try:
                collection = mongo_client[database_name][collection_name]

                df = pd.DataFrame(list(collection.find()))

            finally:
                mongo_client.close()

            if "_id" in df.columns:
                df = df.drop(columns=["_id"])

            df.replace({"na": np.nan}, inplace=True)

            return df

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e

    def export_databricks_table_as_dataframe(self) -> pd.DataFrame:
        connection = None
        cursor = None
        try:
            hostname = os.getenv("DATABRICKS_SERVER_HOSTNAME")
            http_path = os.getenv("DATABRICKS_HTTP_PATH")
            access_token = os.getenv("DATABRICKS_TOKEN")
            catalog = self.data_ingestion_config.databricks_catalog
            schema = self.data_ingestion_config.databricks_schema
            table = self.data_ingestion_config.databricks_table

            missing_settings = [
                name
                for name, value in (
                    ("DATABRICKS_SERVER_HOSTNAME", hostname),
                    ("DATABRICKS_HTTP_PATH", http_path),
                    ("DATABRICKS_TOKEN", access_token),
                    ("DATABRICKS_CATALOG", catalog),
                    ("DATABRICKS_SCHEMA", schema),
                    ("DATABRICKS_TABLE", table),
                )
                if not value
            ]
            if missing_settings:
                raise ValueError(
                    "Missing Databricks settings: "
                    + ", ".join(missing_settings)
                )

            from databricks import sql

            connection = sql.connect(
                server_hostname=hostname,
                http_path=http_path,
                access_token=access_token,
            )
            cursor = connection.cursor()
            table_name = ".".join(
                "`" + identifier.replace("`", "``") + "`"
                for identifier in (catalog, schema, table)
            )
            cursor.execute(f"SELECT * FROM {table_name}")
            columns = [column[0] for column in cursor.description]
            return pd.DataFrame(cursor.fetchall(), columns=columns)
        except Exception as e:
            raise NetworkSecurityException(e, sys) from e
        finally:
            try:
                if cursor is not None:
                    cursor.close()
            finally:
                if connection is not None:
                    connection.close()

    def export_data_into_feature_store(self, dataframe: pd.DataFrame):
        try:
            feature_store_file_path = (
                self.data_ingestion_config.feature_store_file_path
            )

            os.makedirs(
                os.path.dirname(feature_store_file_path),
                exist_ok=True
            )

            dataframe.to_csv(feature_store_file_path, index=False)

            logging.info("Feature store export completed")

            return dataframe

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e

    def split_data_as_train_test(self, dataframe: pd.DataFrame):
        try:
            train_set, test_set = train_test_split(
                dataframe,
                test_size=self.data_ingestion_config.train_test_split_ratio,
                random_state=42
            )

            training_file_path = (
                self.data_ingestion_config.training_file_path
            )

            testing_file_path = (
                self.data_ingestion_config.testing_file_path
            )

            os.makedirs(os.path.dirname(training_file_path), exist_ok=True)
            os.makedirs(os.path.dirname(testing_file_path), exist_ok=True)

            train_set.to_csv(training_file_path, index=False)
            test_set.to_csv(testing_file_path, index=False)

            logging.info("Train and test datasets created successfully")

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e

    def initiate_data_ingestion(self):
        try:
            logging.info("Data ingestion started")

            if self.data_ingestion_config.data_source == "csv":
                dataframe = self.export_csv_as_dataframe()
            elif self.data_ingestion_config.data_source == "databricks":
                dataframe = self.export_databricks_table_as_dataframe()
            else:
                dataframe = self.export_collection_as_dataframe()

            dataframe = self.export_data_into_feature_store(dataframe)

            self.split_data_as_train_test(dataframe)

            dataingestionartifact = DataIngestionArtifact(
                trained_file_path=self.data_ingestion_config.training_file_path,
                test_file_path=self.data_ingestion_config.testing_file_path
            )

            return dataingestionartifact

        except Exception as e:
            raise NetworkSecurityException(e, sys) from e
