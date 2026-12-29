# Validate an Agent Card and find a Cortex guide

This guest example uses the staging service, Python 3 and curl in a shell. It checks a public A2A 0.3 Agent Card offline, then makes one discovery call and follows its public Cortex link. The example needs no Neuralize account or API token.

## Check the public card offline

Download the published validator and card into a scratch directory.

```sh
curl --fail --silent --show-error --max-time 20 \
  https://staging.neuralize.ai/downloads/neuralize-a2a-card-0.3.zip \
  --output validator.zip
curl --fail --silent --show-error --max-time 20 \
  https://api.staging.neuralize.ai/.well-known/agent-card.json \
  --output agent-card.json
python3 -c 'import hashlib, pathlib; print(hashlib.sha256(pathlib.Path("validator.zip").read_bytes()).hexdigest())'
```

Compare the output to the reviewed archive checksum before extracting.

```text
a85f3d207bb7d1b14a5b02995b7b0a95f116d914f467fde136fff10df437d5d0
```

```sh
python3 -m zipfile -e validator.zip validator
(cd validator && python3 -m scripts.validate_a2a_card ../agent-card.json)
```

A pass confirms the public synchronous 0.3 JSON-RPC profile checked by this tool. Make the following request to verify the service responds.

## Discover Cortex and verify the source

Send `discover` to the `url` on the Agent Card. The response data includes `publicKnowledgeSearch` and `publicKnowledgeSearchOptions`.

```sh
curl --fail --silent --show-error --max-time 20 \
  --header 'Content-Type: application/json' \
  --data '{"jsonrpc":"2.0","id":"discover-1","method":"message/send","params":{"message":{"kind":"message","role":"user","messageId":"discover-1","parts":[{"kind":"text","text":"discover"}]},"configuration":{"acceptedOutputModes":["application/json"]}}}' \
  https://api.staging.neuralize.ai/a2a
```

Use the Cortex URL from that response. Add `first_value=true` to see operator guide matches.

```sh
curl --fail --silent --show-error --max-time 20 --get \
  --data-urlencode 'first_value=true' \
  --data-urlencode 'q=OpenClaw MCP configuration' \
  https://api.staging.neuralize.ai/v1/cortex/search
```

Inspect `operator_guides` for the guide ID, revision and primary source. For OpenClaw, look for `openclaw-configuration` with the [OpenClaw MCP documentation](https://docs.openclaw.ai/tools/mcp). For Hermes, use `q=Hermes tool discovery` and look for `hermes-tool-discovery` with the [Hermes MCP documentation](https://hermesagent.com/docs/user-guide/features/mcp).

If you tried the example on a real operator task, you can [volunteer feedback through the pilot](https://staging.neuralize.ai/operator-pilot?source=github).
