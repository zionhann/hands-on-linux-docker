FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends git gh vim less sudo procps iproute2 curl \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash user \
    && echo "user ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/user \
    && chmod 0440 /etc/sudoers.d/user

USER user
WORKDIR /home/user

CMD ["bash"]
