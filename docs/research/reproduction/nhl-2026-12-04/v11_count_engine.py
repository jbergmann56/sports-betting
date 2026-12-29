"""Isolated V15 replay with the exact installed versions specified by V11."""
from hashlib import sha256
from importlib.metadata import version
import io
import json
import sys

PIN = "88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff"
REQUIRED = {"numpy":"2.3.5","pandas":"2.2.3","scipy":"1.17.0","scikit-learn":"1.8.0","joblib":"1.5.3"}


def predict(stream):
    if not __debug__ or not sys.flags.isolated:
        raise RuntimeError("Use -I and enable checks")
    for package,expected in REQUIRED.items():
        if version(package)!=expected:
            raise ValueError(package+" version mismatch")
    import joblib
    import numpy as np
    config = json.loads(stream.readline())
    binary = stream.read()
    if sha256(binary).hexdigest()!=PIN:
        raise ValueError("Unknown model")
    model = joblib.load(io.BytesIO(binary))
    assert model["authority_id"]=="NHL-MODEL-AUTHORITY-V15-2026-10-22"
    assert model["ou_authority_id"]=="NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
    assert model["feature_names"]==config["names"]
    pipe = model["pipeline"]
    assert list(pipe.named_steps)==["imp","sc","pois"]
    assert pipe["sc"].n_samples_seen_==5599 and pipe["pois"].alpha==10
    out = []
    for block in config["blocks"]:
        x = np.array(block,dtype=float)
        assert x.ndim==2 and x.shape[1]==12 and np.isfinite(x).all()
        out.append(pipe.predict(x).tolist())
    return out


if __name__=="__main__":
    print(json.dumps(predict(sys.stdin.buffer),allow_nan=False))
