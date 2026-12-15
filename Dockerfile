FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .
RUN useradd --create-home app
USER app
# Inside a container the port must listen on all interfaces. Publish it to localhost only:
#   docker run -p 127.0.0.1:8787:8787 leanproxy
ENV LEAN_HOST=0.0.0.0
EXPOSE 8787
CMD ["leanproxy"]
