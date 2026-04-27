FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && \
    apt-get install --no-install-recommends -y \
      build-essential \
      python3-dev \
      pkg-config \
      libcairo2-dev \
      libxml2-dev \
      libxslt1-dev \
    && rm -rf /var/lib/apt/lists/* /tmp/*

RUN pip install --no-cache-dir --upgrade pip && \
    YARL_NO_EXTENSIONS=1 pip install --no-cache-dir maigret

# Apply our customizations on top of the upstream Maigret install.
# The patches/ directory contains scripts that modify Maigret's installed
# templates in place — keeps us off a fork and self-heals across releases
# (provided upstream doesn't rename the anchor IDs).
COPY patches/ /app/patches/
RUN python3 /app/patches/add_real_name_field.py

# Bind to all interfaces so Railway's edge can route traffic
ENV FLASK_HOST=0.0.0.0
ENV PORT=5000
EXPOSE 5000

# Maigret reads $PORT, so Railway's injected PORT works automatically
CMD ["sh", "-c", "exec maigret --web \"$PORT\""]
