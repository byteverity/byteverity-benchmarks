# ByteVerity VectorDB v0.3 — erikbern/ann-benchmarks Dockerfile (MIT License)
FROM ann-benchmarks

ARG BV_RELEASE_URL="https://github.com/byteverity/byteverity-benchmarks/releases/download/vectordb-v0.3/byteverity-vectordb-v0.3-linux-x86_64.tar.gz"

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates openssl \
    && rm -rf /var/lib/apt/lists/*

COPY BYTEVERITY_RELEASE_PUBKEY.pem /opt/byteverity/BYTEVERITY_RELEASE_PUBKEY.pem

RUN mkdir -p /opt/byteverity && \
    curl -fsSL "${BV_RELEASE_URL}" -o /tmp/bv.tar.gz && \
    curl -fsSL "${BV_RELEASE_URL}.sig" -o /tmp/bv.tar.gz.sig && \
    openssl pkeyutl -verify -pubin -inkey /opt/byteverity/BYTEVERITY_RELEASE_PUBKEY.pem \
      -rawin -in /tmp/bv.tar.gz -sigfile /tmp/bv.tar.gz.sig && \
    tar -xzf /tmp/bv.tar.gz -C /opt/byteverity --strip-components=1 && \
    rm -f /tmp/bv.tar.gz /tmp/bv.tar.gz.sig

ENV BV_VECTORDB_LIB="/opt/byteverity/lib/libbv_vectordb.so"
ENV PATH="/opt/byteverity/bin:${PATH}"
ENV LD_LIBRARY_PATH="/opt/byteverity/lib:${LD_LIBRARY_PATH}"
