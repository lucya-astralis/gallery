FROM python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a

WORKDIR /srv

RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg62-turbo \
    zlib1g \
    libheif1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.lock .
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY aperture/ ./aperture/
# the release notes Aperture's Changelog place reads
COPY CHANGELOG.md ./

# The process writes into /data (index, control channel, Aperture's state) and
# into /thumbnails and /previews. Nothing else needs to be writable, and
# nothing at all needs root.
RUN useradd --system --uid 10001 --no-create-home aperture \
    && mkdir -p /data /thumbnails /previews \
    && chown -R aperture:aperture /data /thumbnails /previews
USER 10001

ENV PHOTOS_DIR=/photos \
    THUMBS_DIR=/thumbnails \
    PREVIEWS_DIR=/previews \
    DATA_DIR=/data \
    APERTURE_ROLE=all \
    PYTHONUNBUFFERED=1

# 8000 is the gallery, 8090 Aperture. Which of them actually opens is
# decided by APERTURE_ROLE at runtime, not here.
EXPOSE 8000 8090

CMD ["python", "-m", "aperture"]
