import os
import sys

from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging

from networksecurity.entity.artifact_entity import DataTransformationArtifact,ModelTrainerArtifact
from networksecurity.entity.config_entity import ModelTrainerConfig

from networksecurity.utils.ml_utils.model.estimator import NetworkModel
from networksecurity.utils.main_utils.utils import save_object, load_object
from networksecurity.utils.main_utils.utils import load_numpy_array_data,evaluate_models
from networksecurity.utils.ml_utils.metric.classification_metric import get_classification_score


class ModelTrainer:
    def __init__(self,model_trainer_config:ModelTrainerConfig,data_transformation_artifact:DataTransformationArtifact):
        try:
            self.model_trainer_config=model_trainer_config
            self.data_transformation_artifact=data_transformation_artifact
        except Exception as e:
            raise Exception(sys,e)
        
    
import numpy as np
import pandas as pd

from sklearn.ensemble import (
    AdaBoostClassifier,
    GradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)


class ModelTrainer:

    def __init__(self):
        self.models = {}
        self.model_report = {}

    def train_model(self, X_train, y_train, X_test, y_test):
        """
        Train and evaluate multiple classification models.

        Returns:
            trained_models: Dictionary of fitted estimators.
            model_report: Dictionary of evaluation metrics.
        """

        # 1. Define the models and their hyperparameters
        models = {
            "Random Forest": RandomForestClassifier(
                n_estimators=100,
                criterion="gini",
                max_depth=10,
                min_samples_split=2,
                min_samples_leaf=1,
                max_features="sqrt",
                class_weight="balanced",
                random_state=42,
                n_jobs=-1,
            ),

            "Decision Tree": DecisionTreeClassifier(
                criterion="gini",
                splitter="best",
                max_depth=10,
                min_samples_split=2,
                min_samples_leaf=1,
                class_weight="balanced",
                random_state=42,
            ),

            "AdaBoost": AdaBoostClassifier(
                estimator=DecisionTreeClassifier(
                    max_depth=1,
                    random_state=42,
                ),
                n_estimators=50,
                learning_rate=1.0,
                random_state=42,
            ),

            "Logistic Regression": Pipeline([
                ("scaler", StandardScaler()),
                ("classifier", LogisticRegression(
                    C=1.0,
                    solver="lbfgs",
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=42,
                )),
            ]),

            "Gradient Boosting": GradientBoostingClassifier(
                loss="log_loss",
                learning_rate=0.1,
                n_estimators=100,
                subsample=1.0,
                criterion="friedman_mse",
                max_depth=3,
                min_samples_split=2,
                min_samples_leaf=1,
                max_features=None,
                random_state=42,
            ),
        }

        model_report = evaluate_models(
            X_train=X_train,
            y_train=y_train,
            X_test=X_test,
            y_test=y_test,
            models=models,
        )

        best_model_name = max(model_report, key=model_report.get)
        best_model_score = model_report[best_model_name]
        best_model = models[best_model_name]

        y_train_pred = best_model.predict(X_train)
        y_test_pred = best_model.predict(X_test)

        classification_train_metric = get_classification_score(
            y_true=y_train,
            y_pred=y_train_pred,
        )
        classification_test_metric = get_classification_score(
            y_true=y_test,
            y_pred=y_test_pred,
        )

        preprocessor = load_object(
            file_path=self.data_transformation_artifact.transformed_object_file_path
        )

        model_dir_path = os.path.dirname(
            self.model_trainer_config.trained_model_file_path
        )
        os.makedirs(model_dir_path, exist_ok=True)
        
    
        network_model = NetworkModel(
            preprocessor=preprocessor,
            model=best_model,
        )
        save_object(
            self.model_trainer_config.trained_model_file_path,
            obj=network_model,
        )

        model_trainer_artifact = ModelTrainerArtifact(
            trained_model_file_path=self.model_trainer_config.trained_model_file_path,
            train_metric_artifact=classification_train_metric,
            test_metric_artifact=classification_test_metric,
        )

        logging.info(
            "Best model: %s with score: %s",
            best_model_name,
            best_model_score,
        )
        logging.info("Model trainer artifact: %s", model_trainer_artifact)
        return model_trainer_artifact

    def initiate_model_trainer(self)->ModelTrainerArtifact:
        try:
            train_file_path=self.data_transformation_artifact.transformed_train_file_path
            test_file_path=self.data_transformation_artifact.transformed_test_file_path
            
            
            train_arr=load_numpy_array_data(train_file_path)
            test_arr=load_numpy_array_data(test_file_path)
            
            
            x_train, y_train, x_test, y_test=(
                train_arr[:,:-1],
                train_arr[:,-1],
                test_arr[:,:-1],
                test_arr[:,-1],                
            )
            
            
            model_trainer_artifact=self.train_model(x_train,y_train,x_test,y_test)
            return model_trainer_artifact
            
            
        except Exception as e:
            raise NetworkSecurityException(e,sys)