c.JupyterLabS3Browser.connections = {
    "DataSets S3": {
        "accessKeyId": "minioadmin",  # или ваш AWS ключ
        "secretAccessKey": "minioadmin",  # или ваш AWS секрет
        "endpoint": "http://minio:9000",  # URL вашего MinIO/S3
        #"region": "us-east-1",
        #"bucket": "mlflow"  # опционально - автоматически открыть конкретный бакет
    }
}