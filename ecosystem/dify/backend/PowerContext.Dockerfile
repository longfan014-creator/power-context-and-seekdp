FROM python:3.12.11-slim
COPY requirements-powercontext.lock /tmp/requirements-powercontext.lock
RUN pip install --no-cache-dir -c /tmp/requirements-powercontext.lock "powercontext[cli,server]==1.2.0"
ENV POWERCONTEXT_HOME=/data POWERCONTEXT_SERVER_WORKSPACE=/workspace \
    POWERCONTEXT_SERVER_DATABASE_KIND=sqlite \
    POWERCONTEXT_SERVER_DATABASE_URL=sqlite+aiosqlite:////data/powercontext.db \
    POWERCONTEXT_SERVER_HTTP_HOST=0.0.0.0 POWERCONTEXT_SERVER_HTTP_PORT=18001 \
    POWERCONTEXT_SERVER_AUTH_ENABLED=true POWERCONTEXT_SERVER_ACCESS_MODE=enforced
EXPOSE 18001
CMD ["powercontext", "server", "run"]
