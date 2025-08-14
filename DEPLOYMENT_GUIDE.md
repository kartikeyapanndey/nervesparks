# Deployment Guide - Audio-to-Text RAG System

## Overview

This guide provides step-by-step instructions for deploying the Audio-to-Text RAG system in various environments.

## Prerequisites

### System Requirements

- **OS**: Linux (Ubuntu 18.04+), macOS (10.15+), or Windows 10+
- **Python**: 3.8 or higher
- **RAM**: Minimum 8GB, Recommended 16GB+
- **Storage**: Minimum 10GB free space
- **GPU**: Optional but recommended for faster processing

### Software Dependencies

- **FFmpeg**: Required for audio processing
- **Git**: For version control
- **Docker**: For containerized deployment (optional)

## Local Development Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd podcast-rag
```

### 2. Create Virtual Environment

```bash
# Using venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Or using conda
conda create -n podcast-rag python=3.9
conda activate podcast-rag
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables

```bash
# Create .env file
cat > .env << EOF
OPENAI_API_KEY=your_openai_api_key_here
HUGGINGFACE_TOKEN=your_huggingface_token_here
EOF

# Or set directly
export OPENAI_API_KEY="your_openai_api_key_here"
export HUGGINGFACE_TOKEN="your_huggingface_token_here"
```

### 5. Install FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from https://ffmpeg.org/download.html

### 6. Run the Application

```bash
# Using the run script
python run.py

# Or directly with Streamlit
streamlit run app/main.py
```

The application will be available at `http://localhost:8501`

## Docker Deployment

### 1. Build the Docker Image

```bash
docker build -t podcast-rag .
```

### 2. Run with Docker Compose

```bash
# Create .env file with your API keys
echo "OPENAI_API_KEY=your_key_here" > .env
echo "HUGGINGFACE_TOKEN=your_token_here" >> .env

# Run the application
docker-compose -f deployment/docker-compose.yml up -d
```

### 3. Run with Docker Directly

```bash
docker run -d \
  --name podcast-rag \
  -p 8501:8501 \
  -e OPENAI_API_KEY=your_key_here \
  -e HUGGINGFACE_TOKEN=your_token_here \
  -v $(pwd)/data:/app/data \
  podcast-rag
```

## Cloud Deployment

### AWS Deployment

#### Using EC2

1. **Launch EC2 Instance**
   ```bash
   # Ubuntu 20.04 LTS, t3.large or larger
   # Security Group: Allow port 8501
   ```

2. **Connect and Setup**
   ```bash
   ssh -i your-key.pem ubuntu@your-instance-ip
   
   # Update system
   sudo apt update && sudo apt upgrade -y
   
   # Install dependencies
   sudo apt install -y python3-pip python3-venv git ffmpeg
   
   # Clone repository
   git clone <repository-url>
   cd podcast-rag
   
   # Setup virtual environment
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure Environment**
   ```bash
   # Set environment variables
   export OPENAI_API_KEY="your_key_here"
   export HUGGINGFACE_TOKEN="your_token_here"
   
   # Run with nohup for persistence
   nohup streamlit run app/main.py --server.port=8501 --server.address=0.0.0.0 &
   ```

#### Using AWS App Runner

1. **Create Dockerfile** (already provided)
2. **Push to ECR**
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin your-account.dkr.ecr.us-east-1.amazonaws.com
   docker tag podcast-rag:latest your-account.dkr.ecr.us-east-1.amazonaws.com/podcast-rag:latest
   docker push your-account.dkr.ecr.us-east-1.amazonaws.com/podcast-rag:latest
   ```

3. **Deploy with App Runner**
   - Use the ECR image URL
   - Set environment variables
   - Configure port 8501

### Google Cloud Platform

#### Using Cloud Run

1. **Build and Push**
   ```bash
   gcloud builds submit --tag gcr.io/your-project/podcast-rag
   ```

2. **Deploy**
   ```bash
   gcloud run deploy podcast-rag \
     --image gcr.io/your-project/podcast-rag \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --port 8501 \
     --set-env-vars OPENAI_API_KEY=your_key_here
   ```

### Azure Deployment

#### Using Azure Container Instances

1. **Build and Push to ACR**
   ```bash
   az acr build --registry your-registry --image podcast-rag .
   ```

2. **Deploy**
   ```bash
   az container create \
     --resource-group your-rg \
     --name podcast-rag \
     --image your-registry.azurecr.io/podcast-rag:latest \
     --ports 8501 \
     --environment-variables OPENAI_API_KEY=your_key_here
   ```

## Production Deployment

### Using Kubernetes

1. **Create Namespace**
   ```bash
   kubectl create namespace podcast-rag
   ```

2. **Create ConfigMap for Environment Variables**
   ```yaml
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: podcast-rag-config
     namespace: podcast-rag
   data:
     OPENAI_API_KEY: "your_key_here"
     HUGGINGFACE_TOKEN: "your_token_here"
   ```

3. **Create Deployment**
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: podcast-rag
     namespace: podcast-rag
   spec:
     replicas: 2
     selector:
       matchLabels:
         app: podcast-rag
     template:
       metadata:
         labels:
           app: podcast-rag
       spec:
         containers:
         - name: podcast-rag
           image: your-registry/podcast-rag:latest
           ports:
           - containerPort: 8501
           envFrom:
           - configMapRef:
               name: podcast-rag-config
           resources:
             requests:
               memory: "2Gi"
               cpu: "500m"
             limits:
               memory: "4Gi"
               cpu: "1000m"
   ```

4. **Create Service**
   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: podcast-rag-service
     namespace: podcast-rag
   spec:
     selector:
       app: podcast-rag
     ports:
     - port: 80
       targetPort: 8501
     type: LoadBalancer
   ```

### Using Docker Swarm

1. **Initialize Swarm**
   ```bash
   docker swarm init
   ```

2. **Deploy Stack**
   ```bash
   docker stack deploy -c deployment/docker-compose.yml podcast-rag
   ```

## Monitoring and Logging

### Health Checks

The application includes health check endpoints:

- **Health Check**: `http://your-domain:8501/_stcore/health`
- **Metrics**: Available through Streamlit's built-in monitoring

### Logging

Configure logging in `config.py`:

```python
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "podcast_rag.log",
}
```

### Monitoring with Prometheus

Add Prometheus monitoring:

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'podcast-rag'
    static_configs:
      - targets: ['localhost:8501']
```

## Security Considerations

### API Key Management

- Use environment variables for sensitive data
- Rotate API keys regularly
- Use IAM roles in cloud environments
- Consider using a secrets management service

### Network Security

- Use HTTPS in production
- Configure firewalls to restrict access
- Use VPN for internal deployments
- Implement rate limiting

### Data Security

- Encrypt data at rest
- Use secure file uploads
- Implement access controls
- Regular security audits

## Performance Optimization

### Scaling

- **Horizontal Scaling**: Deploy multiple instances behind a load balancer
- **Vertical Scaling**: Increase CPU/memory for single instances
- **Caching**: Implement Redis for session storage
- **CDN**: Use CDN for static assets

### Resource Optimization

- **Model Caching**: Cache Whisper and embedding models
- **Batch Processing**: Process multiple files in batches
- **Async Processing**: Use background tasks for long-running operations
- **Database Optimization**: Optimize vector database queries

## Troubleshooting

### Common Issues

1. **FFmpeg Not Found**
   ```bash
   # Install FFmpeg
   sudo apt install ffmpeg  # Ubuntu
   brew install ffmpeg      # macOS
   ```

2. **CUDA/GPU Issues**
   ```bash
   # Install CUDA toolkit
   pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

3. **Memory Issues**
   - Increase system memory
   - Use smaller Whisper models
   - Implement batch processing

4. **API Key Issues**
   ```bash
   # Verify environment variables
   echo $OPENAI_API_KEY
   echo $HUGGINGFACE_TOKEN
   ```

### Debug Mode

Run in debug mode for detailed logs:

```bash
streamlit run app/main.py --logger.level=debug
```

## Backup and Recovery

### Data Backup

```bash
# Backup data directory
tar -czf backup-$(date +%Y%m%d).tar.gz data/

# Backup vector database
cp -r data/embeddings/ backup-embeddings/
```

### Recovery

```bash
# Restore data
tar -xzf backup-YYYYMMDD.tar.gz

# Restart application
docker-compose restart
```

## Support

For issues and support:

1. Check the troubleshooting section
2. Review logs in `podcast_rag.log`
3. Create an issue in the GitHub repository
4. Contact the development team

## Updates and Maintenance

### Updating the Application

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart application
docker-compose down && docker-compose up -d
```

### Regular Maintenance

- Monitor disk space usage
- Clean up old audio files
- Update dependencies monthly
- Review and rotate API keys
- Backup data regularly 