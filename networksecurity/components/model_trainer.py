import os
import sys

from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging

from networksecurity.entity.artifact_entity import DataTransformationArtifact,ModelTrainerArtifact
from networksecurity.entity.config_entity import ModelTrainerConfig

from networksecurity.utils.ml_utils.model.estimator import NetworkModel
from networksecurity.utils.main_utils.utils import save_object, load_object
from networksecurity.utils.main_utils.utils import load_numpy_array_data,evaluate_models
from networksecurity.utils.main_utils.metric.classification_metric import get_classification_score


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

        model_report:dict=evaluate_models(X_train=X_train,y_train=y_train,X_test=x_test,y_test=y_test,models=models,parms=params)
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
            
            
            model=self.train_model(x_train,y_train)
            
            
        except Exception as e:
            raise NetworkSecurityException(e,sys)