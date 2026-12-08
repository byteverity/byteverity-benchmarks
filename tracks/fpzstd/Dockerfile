# Clean-Room Ubuntu 24.04 Reproduction Container for ByteVerity fpzstd 2.0.0 (MIT License)
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && \
    apt-get install -y -qq ca-certificates curl openssl python3 time zstd pigz gzip xz-utils bzip2 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /opt/byteverity-fpzstd-bench
COPY BYTEVERITY_RELEASE_PUBKEY.pem /opt/byteverity-fpzstd-bench/
COPY reproduce_silesia_benchmark.py /opt/byteverity-fpzstd-bench/

# Mount byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz (+ .sig) at /release:
#   docker run --rm -v ./release:/release:ro bv-fpzstd-silesia bash -c '
#     openssl pkeyutl -verify -pubin -inkey BYTEVERITY_RELEASE_PUBKEY.pem -rawin \
#       -in /release/byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz \
#       -sigfile /release/byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz.sig &&
#     tar -xzf /release/byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz -C /opt/fpzstd --strip-components=1 &&
#     python3 reproduce_silesia_benchmark.py --fpzstd /opt/fpzstd/bin/fpzstd_avx2 --synthetic-mb 32 --out /tmp/out.json
#   '
CMD ["python3", "reproduce_silesia_benchmark.py", "--help"]
