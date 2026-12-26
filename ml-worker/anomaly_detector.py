"""Anomaly detection using Isolation Forest."""
import pickle
from datetime import datetime
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pandas as pd
import numpy as np
import config


class AnomalyDetector:
    """Detect anomalies in log features using Isolation Forest."""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.trained_at = None
        self.n_samples_trained = 0
    
    def train(self, features_df):
        """
        Train the Isolation Forest model.
        
        Args:
            features_df: DataFrame with features
        """
        if features_df.empty:
            print("⚠️  No data to train on")
            return False
        
        # Get feature columns (exclude metadata)
        self.feature_columns = [
            'request_count',
            'error_rate',
            'unique_ips_count',
            'countries_count',
            'services_count',
            'event_types_count',
            'failed_logins',
            'night_activity_rate',
            'critical_errors',
            'avg_time_between_requests',
            'std_time_between_requests'
        ]
        
        # Prepare training data
        X = features_df[self.feature_columns].fillna(0)
        
        if len(X) < 10:
            print(f"⚠️  Not enough samples to train ({len(X)} < 10)")
            return False
        
        print(f"🎓 Training on {len(X)} samples...")
        
        # Normalize features
        self.scaler = StandardScaler()
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Isolation Forest
        self.model = IsolationForest(
            contamination=config.CONTAMINATION,
            n_estimators=config.N_ESTIMATORS,
            max_samples=min(config.MAX_SAMPLES, len(X)),
            random_state=42,
            n_jobs=-1,  # Use all CPU cores
            verbose=0
        )
        
        self.model.fit(X_scaled)
        
        self.trained_at = datetime.utcnow()
        self.n_samples_trained = len(X)
        
        print(f"✅ Model trained successfully")
        print(f"   - Contamination: {config.CONTAMINATION}")
        print(f"   - Estimators: {config.N_ESTIMATORS}")
        print(f"   - Features: {len(self.feature_columns)}")
        
        return True
    
    def predict(self, features_df):
        """
        Predict anomalies in features.
        
        Returns:
            DataFrame with anomaly scores and predictions
        """
        if self.model is None:
            print("❌ Model not trained yet")
            return pd.DataFrame()
        
        if features_df.empty:
            return pd.DataFrame()
        
        # Prepare data
        X = features_df[self.feature_columns].fillna(0)
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)  # -1 = anomaly, 1 = normal
        scores = self.model.score_samples(X_scaled)  # Lower = more anomalous
        
        # Convert to anomaly scores (0 to 1, higher = more anomalous)
        # Normalize scores to [0, 1] range
        min_score = scores.min()
        max_score = scores.max()
        
        if max_score - min_score > 0:
            anomaly_scores = 1 - (scores - min_score) / (max_score - min_score)
        else:
            anomaly_scores = np.zeros_like(scores)
        
        # Add results to dataframe
        results = features_df.copy()
        results['anomaly_score'] = anomaly_scores
        results['is_anomaly'] = predictions == -1
        results['detected_at'] = datetime.utcnow()
        
        # Only keep anomalies above threshold
        anomalies = results[results['anomaly_score'] >= config.ANOMALY_THRESHOLD]
        
        if len(anomalies) > 0:
            print(f"🚨 Detected {len(anomalies)} anomalies (threshold: {config.ANOMALY_THRESHOLD})")
            
            # Show top anomalies
            top_anomalies = anomalies.nlargest(5, 'anomaly_score')
            for _, row in top_anomalies.iterrows():
                print(f"   - {row['entity_type']} {row['entity_id']}: score={row['anomaly_score']:.3f}")
        else:
            print(f"✓ No anomalies detected (threshold: {config.ANOMALY_THRESHOLD})")
        
        return anomalies
    
    def get_feature_importance(self, features_df):
        """
        Get feature importance (approximation for Isolation Forest).
        
        Returns:
            dict with feature importances
        """
        if self.model is None or features_df.empty:
            return {}
        
        # For Isolation Forest, we approximate importance by variance
        X = features_df[self.feature_columns].fillna(0)
        variances = X.var()
        
        # Normalize to sum to 1
        total_var = variances.sum()
        if total_var > 0:
            importances = (variances / total_var).to_dict()
        else:
            importances = {col: 0 for col in self.feature_columns}
        
        return dict(sorted(importances.items(), key=lambda x: x[1], reverse=True))
    
    def save_model(self, filepath):
        """Save model to file."""
        if self.model is None:
            print("❌ No model to save")
            return False
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'trained_at': self.trained_at,
            'n_samples_trained': self.n_samples_trained,
            'config': {
                'contamination': config.CONTAMINATION,
                'n_estimators': config.N_ESTIMATORS,
                'threshold': config.ANOMALY_THRESHOLD
            }
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"💾 Model saved to {filepath}")
        return True
    
    def load_model(self, filepath):
        """Load model from file."""
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.model = model_data['model']
            self.scaler = model_data['scaler']
            self.feature_columns = model_data['feature_columns']
            self.trained_at = model_data['trained_at']
            self.n_samples_trained = model_data['n_samples_trained']
            
            print(f"✅ Model loaded from {filepath}")
            print(f"   Trained at: {self.trained_at}")
            print(f"   Samples: {self.n_samples_trained}")
            return True
        
        except FileNotFoundError:
            print(f"⚠️  Model file not found: {filepath}")
            return False
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
