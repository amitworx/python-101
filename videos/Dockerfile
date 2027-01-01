FROM python:3.15-slim
RUN pip install --no-cache-dir jupyterlab==4.7.0
RUN jupyter labextension disable "@jupyterlab/apputils-extension:announcements"
WORKDIR /videos
# No password is needed, because compose.yaml only opens the port to your own computer.
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--allow-root", "--no-browser", "--IdentityProvider.token=", "--ServerApp.allow_remote_access=False"]
