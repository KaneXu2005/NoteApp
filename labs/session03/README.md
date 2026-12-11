# Session 03 Symmetric Encryption

**Author:** Xu Jiexiang.

Classroom Parts 1 and 2 follow slide 30. All inputs are locally generated teaching data.

```sh
python3 -m venv .venv
.venv/bin/pip install -r labs/session03/requirements.txt
.venv/bin/python labs/session03/caesar.py
.venv/bin/python labs/session03/task2.py --run
```

- Caesar cipher: preserves case, spaces and punctuation. All 26 candidate shifts receive a chi-square score against English letter frequencies. Rankings are statistical estimates; short or non-English texts may be misclassified, so successful recovery is not guaranteed.
- Images: encryption operates on decoded RGB pixels, rather than compressed PNG data. ECB uses PKCS7 padding; GCM uses a random 256-bit key and random 12-byte nonce.
- Complete ciphertext remains in memory for recovery checks. Output images visualize a truncated copy of ciphertext pixels and are not decryptable backups. Keys are not written to the repository.
- Under the same AES key, ECB maps repeated plaintext blocks to repeated ciphertext blocks and preserves patterns. GCM hides patterns and rejects tampering through its authentication tag.

![Original / ECB / GCM](task2_output/comparison.png)

Actual output is in [results.txt](results.txt). Comment column encryption is a separate subsequent commit.
