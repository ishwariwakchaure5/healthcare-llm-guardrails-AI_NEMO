#!/usr/bin/env python3
"""Repository entrypoint for the Healthcare AI NeMo app."""

from nemo_web_interface import app


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
