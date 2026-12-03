"""Serve the MustaCHE dashboard with a bounded, stateless hosted example."""

import os
import platform
from copy import deepcopy
from functools import lru_cache
from importlib.metadata import version

from flask import g, jsonify, request

from mustache import create_app as create_mustache_app


def create_app():
    mode = os.environ.get("MUSTACHE_CONTAINER_MODE", "preview")
    app = create_mustache_app()
    if mode == "local":
        return app
    if mode != "preview":
        raise ValueError("MUSTACHE_CONTAINER_MODE must be 'preview' or 'local'.")

    app.config.update(MUSTACHE_HOSTED_PREVIEW=True, MAX_CONTENT_LENGTH=16 * 1024)

    @lru_cache(maxsize=1)
    def iris_snapshot():
        from mustache.core.sample_datasets import load_dataset
        from mustache.routes import build_batch_snapshot

        frame, info = load_dataset("iris")
        return build_batch_snapshot(
            frame, info.name, 2, 10, 2, metric="euclidean", algorithm="core-sg",
        )

    @app.before_request
    def prepare_preview_request():
        endpoint = request.endpoint
        if endpoint in {"static", "health"}:
            return None
        if endpoint == "main.index":
            g.mustache_analysis = {}
            return None
        if endpoint == "main.batch_process":
            if request.files or request.form:
                return jsonify(error="The hosted preview runs the built-in Iris example."), 400
            _, payload = iris_snapshot()
            return jsonify(payload)
        if endpoint in {
            "main.inspect_group", "main.inspect_point", "main.cut_dendrogram",
            "main.export_branches_csv",
        }:
            # Every request starts from the same Iris results, even on a cold
            # instance. The dashboard sends its current selection on each cut
            # and CSV export; writes never affect the cached snapshot.
            state, _ = iris_snapshot()
            g.mustache_analysis = deepcopy(state)
            return None
        return jsonify(error="This operation is unavailable in the hosted preview."), 404

    @app.get("/healthz")
    def health():
        from core_sg import _mst_kruskal, _reweight

        return jsonify(
            python=platform.python_version(),
            mustache=version("mustache-core"),
            core_sg=version("core-sg-mustache"),
            native_extensions=[_mst_kruskal.__name__, _reweight.__name__],
            mode="preview",
        )

    return app
