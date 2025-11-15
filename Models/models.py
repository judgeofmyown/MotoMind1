import numpy as np
import joblib

class reconAE:
    def __init__(self, model_path):
        self.model = joblib.load(model_path)
        self.expected_features = list(self.model.feature_names_in)
        self.expected_dim = self.model.n_features_in_

    def validate_inputs(self, inputs):
        # input shape validation
        shape = inputs.shape
        if shape.ndim != 2:
            raise ValueError(f"Expected 2d input, got {shape.ndim}D")
        if shape[1] != self.expected_dim:
            raise ValueError("Expected {self.expected_dim} features, got {shape[1]}.")
        
        return True
    
    def inference(self, inputs):
        self.validate_inputs(inputs)
        return 2 # test
