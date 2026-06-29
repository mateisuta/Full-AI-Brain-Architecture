import os
import subprocess

def _generate_dockerfile(project_type: str, dest_dir: str):
    """Generates a standard Dockerfile based on the project type."""
    dockerfile_path = os.path.join(dest_dir, "Dockerfile")
    
    if project_type == "python":
        content = """FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "main.py"]
"""
    elif project_type == "node":
        content = """FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
"""
    else:
        return f"ERROR: Unsupported project type '{project_type}'."
        
    with open(dockerfile_path, "w") as f:
        f.write(content)
    return "Dockerfile generated."

def _generate_docker_compose(dest_dir: str):
    """Generates a docker-compose.yml file."""
    compose_path = os.path.join(dest_dir, "docker-compose.yml")
    content = """version: '3.8'
services:
  app:
    build: .
    restart: always
    ports:
      - "8000:8000"
    environment:
      - NODE_ENV=production
"""
    with open(compose_path, "w") as f:
        f.write(content)
    return "docker-compose.yml generated."

def prepare_deployment(target_dir: str, project_type: str) -> str:
    """
    Prepares a directory for deployment by autonomously writing a Dockerfile and docker-compose.yml.
    project_type can be 'python' or 'node'.
    """
    if not os.path.exists(target_dir):
        return f"ERROR: Directory '{target_dir}' does not exist."
        
    res1 = _generate_dockerfile(project_type, target_dir)
    if "ERROR" in res1:
        return res1
        
    res2 = _generate_docker_compose(target_dir)
    
    return f"SUCCESS: Deployment files injected into '{target_dir}'. Ready for SSH transfer."

def deploy_to_cloud(target_dir: str, server_ip: str, user: str = "root") -> str:
    """
    Simulates or executes the secure SSH transfer of the deployment package to a remote cloud server.
    """
    # In production, use paramiko or subprocess to run:
    # scp -r {target_dir} {user}@{server_ip}:/opt/app
    # ssh {user}@{server_ip} "cd /opt/app && docker-compose up -d --build"
    
    command = f"scp -r {target_dir} {user}@{server_ip}:/opt/pablo_deploy && ssh {user}@{server_ip} 'cd /opt/pablo_deploy && docker-compose up -d --build'"
    
    return f"DEPLOYMENT INITIATED. To execute manually, run:\n{command}\n(Ensure SSH keys are configured)"
