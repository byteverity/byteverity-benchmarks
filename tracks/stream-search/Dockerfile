# Clean-Room Ubuntu 24.04 Reproduction Container for ByteVerity Stream-Search Portable v2.0 (MIT License)
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && \
    apt-get install -y -qq ca-certificates curl openssl python3 ripgrep gcc libc6-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /opt/byteverity-stream-search
COPY BYTEVERITY_RELEASE_PUBKEY.pem /opt/byteverity-stream-search/
COPY engines/ /opt/byteverity-stream-search/engines/
COPY qualify_rebar.py /opt/byteverity-stream-search/

# Mount byteverity-stream-search-v2.0-linux-x86_64.tar.gz (+ .sig) at /release or pass RELEASE_BASE_URL:
#   docker run --rm -v ./release:/release:ro bv-rebar-streaming bash -c '
#     openssl pkeyutl -verify -pubin -inkey BYTEVERITY_RELEASE_PUBKEY.pem -rawin \
#       -in /release/byteverity-stream-search-v2.0-linux-x86_64.tar.gz \
#       -sigfile /release/byteverity-stream-search-v2.0-linux-x86_64.tar.gz.sig &&
#     tar -xzf /release/byteverity-stream-search-v2.0-linux-x86_64.tar.gz -C /opt/bv --strip-components=1 &&
#     /opt/bv/bin/rebar-fpstream --version
#   '
CMD ["python3", "--version"]
