# INFRA-006-H1 | Dependency security closure and reproducible package handoff

Status: **executable security closure PASS; separate independent security review and host qualification remain required**

Date: 2026-12-19 ET  
Assignment: `docs/coordination/INFRA-006-H1-ASSIGNMENT.md`  
Prior qualification: `58c017140c6bddd89dd782d81ee7b7e12ad9371d`  
Pinned upstream: `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e`

This report records the bounded dependency-security closure using the retained, previously qualified x86_64 Elixir/Mix environment. It preserves the prior five-file Symphony hardening patch, closes the remaining Hex advisories through compatible dependency upgrades, adds deterministic security regressions, and packages the exact tested handoff. No credentials, live tracker requests, issue dispatch, public listener, Oracle, MacBook, Jarvis, paid service, production change, or upstream push was used.

## Toolchain and acquisition provenance

- Architecture: x86_64 Linux.
- Elixir: 1.19.5, compiled with Erlang/OTP 28.
- Erlang/OTP: 28.5.
- Hex: 2.8.0 for OTP 28.
- Rebar: 3.28.0 for OTP 28.
- CMake: 4.1.2 portable build, used by the lazy_html build path.
- Upstream source was cloned from the official repository with certificate validation enabled and checked out at the pinned commit.
- Upstream `LICENSE` SHA-256: `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`.
- Toolchain provenance retained from the qualified environment:
  - mise: `c2857f0ac537563ddd883127d8f7f8278d9cce7bf3705559eb4bf19ff7116b1d`
  - ncurses source: `136d91bc269a9a5785e5f9e980bc76ab57428f604ce3e5a5a90cebc767971cc6`
  - OTP 28.5 source archive: `2c7e8ca23e6864eb20eff5d44738bfa123aed8cd21ed6d98e533d751eee28d9c`
  - Hex archive: `fe57c8600fd26410233bfe5fc23b94208362cf3958d1461cd026c594eace67b2`
  - Rebar archive: `58db4c47476c9ba39e668c7fb0b3121381971e38397409956a4a60e1a0152082`
  - CMake archive: `773cc679c3a7395413bd096523f8e5d6c39f8718af4e12eb4e4195f72f35e4ab`
- Hex acquisition used the executor's trusted CA bundle through `HEX_CACERTS_PATH`; certificate and hostname verification remained enabled. No TLS verification bypass was used.

## Exact tested identity

- Complete patch SHA-256: `5b3e6d9e457a29ebf5fc578fe7b08c201d55752077b312d186c39ba8201a3afa`
- Complete patch size: 44,238 bytes.
- `mix.exs` SHA-256: `edd93216b849aa0e3bf486e120fb2782d218f04e9d7b5473f28ab41ed5aebc3e`
- `mix.lock` SHA-256: `b1acd9e3167b6cf00eaa791c96005d334c0b437d9c97cf3c7e124b588abb3975`
- New dependency regression test SHA-256: `c226e1ec68ed271765307f934df80eb6d4a6a776aadb5dc553e49826e9aa51e7`
- Ecto compatibility correction SHA-256: `cb45167bcf561644843dcc78adc1df74399656345f361af65acfe37edbced9e3`

The complete patch includes the prior security hardening, dependency declarations and lock changes, the Ecto compatibility correction that restores rejection of an empty Codex command under the upgraded Ecto release, and the new regression test file.

## Advisory disposition

Authoritative advisory records were checked against the final resolved lock. Sources include the Erlang Ecosystem Foundation CNA, OSV, and Hex package advisory pages.

| Package | Previous | Final | Advisory disposition |
|---|---:|---:|---|
| `lazy_html` | 0.1.10 | 0.1.17 | EEF-CVE-2026-92106 fixed at 0.1.13; final version is beyond the fixed release. [EEF record](https://cna.erlef.org/cves/CVE-2026-92106.html) |
| `phoenix_live_view` | 1.1.25 | 1.1.36 | EEF-CVE-2026-64941 fixed at 1.1.33; EEF-CVE-2026-126334 at 1.1.34; EEF-CVE-2026-144442 at 1.1.35; EEF-CVE-2026-144882 and EEF-CVE-2026-134907 at 1.1.36. [EEF 64941](https://cna.erlef.org/cves/CVE-2026-64941.html), [EEF 126334](https://cna.erlef.org/cves/CVE-2026-126334.html), [EEF 144442](https://cna.erlef.org/cves/CVE-2026-144442.html), [EEF 134907](https://cna.erlef.org/cves/CVE-2026-134907.html) |
| `yaml_elixir` | 2.12.0 | 2.13.1 | EEF-CVE-2026-140436 fixed at 2.13.0; final version is beyond the fixed release. [EEF record](https://cna.erlef.org/cves/CVE-2026-140436.html) |
| `decimal` | 2.4.1 | 3.2.1 | EEF-CVE-2026-32686 fixed at 3.0.0 and EEF-CVE-2026-97853 fixed at 3.1.2; final version is beyond both fixed releases. [EEF 32686](https://cna.erlef.org/cves/CVE-2026-32686.html), [EEF 97853](https://cna.erlef.org/cves/CVE-2026-97853.html) |
| `ecto` | 3.13.5 | 3.15.0 | EEF-CVE-2026-118391 fixed at 3.14.3; final version is beyond the fixed release. [EEF record](https://cna.erlef.org/cves/CVE-2026-118391.html) |

Required transitive compatibility upgrades included `solid` 1.5.3, `date_time_parser` 1.5.0, `elixir_make` 0.10.1, and `fine` 0.2.0. The final dependency graph contains no retired or advisory packages.

## Executed gates

All commands ran against the final scratch package with the trusted CA bundle configured.

- `mix deps.update lazy_html phoenix_live_view yaml_elixir solid ecto`: PASS.
- `mix hex.audit`: PASS, `No retired or security advisory packages found`.
- `mix build`: PASS, escript generated.
- `mix format --check-formatted`: PASS.
- Targeted security and hardening suite: **31 tests, 0 failures**.
- Full non-live suite: **297 tests, 0 failures, 6 live tests excluded**.
- Full non-live coverage: **297 tests, 0 failures, 100.00% total coverage**.
- `mix specs.check`: PASS.
- `mix lint`: PASS, 80 source files, 1,851 mods/funs, no Credo issues.
- `mix dialyzer --format short`: PASS, 0 errors, 0 skipped.
- `git diff --check`: PASS.

New deterministic regressions cover:

1. YamlElixir nested-anchor expansion is stopped by the `:max_nodes` budget.
2. Phoenix LiveView rejects attacker-controlled dynamic tag syntax.
3. Decimal rejects oversized exponent parsing and excessive rounding places.
4. The resolved package versions are asserted at the security-fixed versions used by this handoff.

## Clean-checkout reproducibility

A separate clean checkout was cloned from the official upstream repository, checked out at the exact pinned commit, and patched with the complete package patch.

- `git apply --check`: PASS.
- Applied `mix.lock` SHA-256 matched the tested lock: `b1acd9e3167b6cf00eaa791c96005d334c0b437d9c97cf3c7e124b588abb3975`.
- `mix deps.get`: PASS.
- Clean-checkout `mix build`: PASS.
- Clean-checkout targeted suite: **31 tests, 0 failures**.
- Clean-checkout `mix hex.audit`: PASS.
- `git apply --check -R` against the applied clean checkout: PASS.

## Reproducible package handoff

The locally assembled deterministic package contains:

- `INFRA-006-H1-DEPENDENCY-CLOSURE.patch`
- `mix.exs`
- `mix.lock`
- `dependency_security_test.exs`
- `SOURCE-IDENTITY.txt`
- `INSTALL-ROLLBACK.md`
- `SHA256SUMS`

Deterministic package archive:

- Filename: `SacoCast-INFRA-006-H1-Symphony-package.tar.gz`
- SHA-256: `ca7f2a35083b962f247267ca79b40382802eeeb2e6bf31b146ccd0507794f4ab`
- Size: 20,239 bytes.

Package input checksums:

```
9f27d87c20f61ce5efc1a63ed70690fa2f6c514af09df7ffeae1abb49b068559  INSTALL-ROLLBACK.md
649e17d62e99b46bf0f497061d8b7527721ccd7909fd20dc57338343b2ed88d4  SOURCE-IDENTITY.txt
5b3e6d9e457a29ebf5fc578fe7b08c201d55752077b312d186c39ba8201a3afa  INFRA-006-H1-DEPENDENCY-CLOSURE.patch
edd93216b849aa0e3bf486e120fb2782d218f04e9d7b5473f28ab41ed5aebc3e  mix.exs
b1acd9e3167b6cf00eaa791c96005d334c0b437d9c97cf3c7e124b588abb3975  mix.lock
c226e1ec68ed271765307f934df80eb6d4a6a776aadb5dc553e49826e9aa51e7  dependency_security_test.exs
```

Installation applies the patch only to the pinned upstream commit, verifies the package checksums, uses a trusted CA bundle, runs `mix hex.audit`, and executes the complete non-live gates. Rollback stops any local process, reverses the exact patch with `git apply -R`, restores the pinned upstream checkout, and discards isolated build output and credentials. The full procedures are included in `INSTALL-ROLLBACK.md` in the package manifest above.

## Remaining gates

- The dependency audit and executable package qualification are closed successfully.
- This is not a production installation, host qualification, live model run, or D1 acceptance.
- ARM64 was not tested in this segment and remains unqualified.
- A separate independent security review is still required before any installation or integration decision.
- No source, workflow, deployment, or production files in SacoCast were changed.

## Complete reproducible patch

Apply this patch only to `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e`.

```diff
diff --git a/elixir/lib/symphony_elixir/codex/app_server.ex b/elixir/lib/symphony_elixir/codex/app_server.ex
index ae3db62..2cf085c 100644
--- a/elixir/lib/symphony_elixir/codex/app_server.ex
+++ b/elixir/lib/symphony_elixir/codex/app_server.ex
@@ -11,6 +11,12 @@ defmodule SymphonyElixir.Codex.AppServer do
   @turn_start_id 3
   @port_line_bytes 1_048_576
   @max_stream_log_bytes 1_000
+  @common_tracker_secret_environment_names [
+    "GITHUB_TOKEN",
+    "GH_TOKEN",
+    "GITHUB_ENTERPRISE_TOKEN",
+    "GH_ENTERPRISE_TOKEN"
+  ]
   @type session :: %{
           port: port(),
           metadata: map(),
@@ -238,18 +244,23 @@ defmodule SymphonyElixir.Codex.AppServer do
   end
 
   defp tracker_secret_port_env(dynamic_tool_binding) do
-    dynamic_tool_binding.secret_environment_names
+    tracker_secret_environment_names(dynamic_tool_binding)
     |> valid_environment_names()
     |> Enum.map(fn name -> {String.to_charlist(name), false} end)
   end
 
   defp tracker_secret_unset_command(dynamic_tool_binding) do
-    case dynamic_tool_binding.secret_environment_names |> valid_environment_names() do
+    case tracker_secret_environment_names(dynamic_tool_binding) |> valid_environment_names() do
       [] -> nil
       names -> "unset " <> Enum.join(names, " ")
     end
   end
 
+  defp tracker_secret_environment_names(dynamic_tool_binding) do
+    (dynamic_tool_binding.secret_environment_names ++ @common_tracker_secret_environment_names)
+    |> Enum.uniq()
+  end
+
   defp valid_environment_names(names) do
     Enum.filter(names, fn name ->
       is_binary(name) and String.match?(name, ~r/^[A-Za-z_][A-Za-z0-9_]*$/)
diff --git a/elixir/lib/symphony_elixir/config/schema.ex b/elixir/lib/symphony_elixir/config/schema.ex
index 6ebb278..c240bca 100644
--- a/elixir/lib/symphony_elixir/config/schema.ex
+++ b/elixir/lib/symphony_elixir/config/schema.ex
@@ -215,7 +215,7 @@ defmodule SymphonyElixir.Config.Schema do
       )
       |> validate_required([:command])
       |> validate_change(:command, fn :command, command ->
-        if command != "" and String.trim(command) == "" do
+        if is_binary(command) and String.trim(command) == "" do
           [command: "can't be blank"]
         else
           []
diff --git a/elixir/lib/symphony_elixir/github/agent_tool.ex b/elixir/lib/symphony_elixir/github/agent_tool.ex
index 9b42aa7..0ca7891 100644
--- a/elixir/lib/symphony_elixir/github/agent_tool.ex
+++ b/elixir/lib/symphony_elixir/github/agent_tool.ex
@@ -6,9 +6,10 @@ defmodule SymphonyElixir.GitHub.AgentTool do
   alias SymphonyElixir.GitHub.Client
 
   @github_api_tool "github_api"
-  @allowed_methods ["GET", "POST", "PATCH", "PUT", "DELETE"]
+  @allowed_methods ["GET"]
   @github_api_description """
-  Execute a GitHub REST API request using Symphony's configured auth.
+  Read one issue from Symphony's configured GitHub repository using host-side auth.
+  This tool is intentionally read-only and cannot access alternate repositories.
   """
   @github_api_input_schema %{
     "type" => "object",
@@ -18,11 +19,11 @@ defmodule SymphonyElixir.GitHub.AgentTool do
       "method" => %{
         "type" => "string",
         "enum" => @allowed_methods,
-        "description" => "GitHub REST method."
+        "description" => "Only GET is permitted."
       },
       "path" => %{
         "type" => "string",
-        "description" => "GitHub REST path such as /repos/owner/repo/issues/1/comments."
+        "description" => "Exact issue path /repos/<configured-owner>/<configured-repo>/issues/<number>."
       },
       "params" => %{
         "type" => ["object", "null"],
@@ -56,28 +57,30 @@ defmodule SymphonyElixir.GitHub.AgentTool do
 
   defp execute_github_api(arguments, opts) do
     github_client = Keyword.get(opts, :github_client, &Client.request/5)
-    client_opts = Keyword.take(opts, [:tracker_settings])
+    tracker_settings = Keyword.get(opts, :tracker_settings)
+    client_opts = if is_map(tracker_settings), do: [tracker_settings: tracker_settings], else: []
 
-    with {:ok, method, path, params, body} <- normalize_arguments(arguments),
+    with {:ok, method, path, params, body} <- normalize_arguments(arguments, tracker_settings),
          {:ok, %{status: status, body: response_body}} <-
            github_client.(method, path, params, body, client_opts),
          true <- is_integer(status) do
-      rest_response(status, response_body)
+      rest_response(status, Client.redact_tool_payload(response_body, tracker_settings))
     else
       {:error, reason} -> failure_response(tool_error_payload(reason))
       _ -> failure_response(tool_error_payload(:github_unknown_payload))
     end
   end
 
-  defp normalize_arguments(arguments) when is_map(arguments) do
+  defp normalize_arguments(arguments, tracker_settings) when is_map(arguments) and is_map(tracker_settings) do
     with {:ok, method} <- normalize_method(Map.get(arguments, "method")),
-         {:ok, path} <- normalize_path(Map.get(arguments, "path")),
-         {:ok, params} <- normalize_params(Map.get(arguments, "params")) do
-      {:ok, method, path, params, Map.get(arguments, "body")}
+         {:ok, path} <- normalize_path(Map.get(arguments, "path"), tracker_settings),
+         {:ok, params} <- normalize_params(Map.get(arguments, "params")),
+         :ok <- normalize_body(Map.get(arguments, "body")) do
+      {:ok, method, path, params, nil}
     end
   end
 
-  defp normalize_arguments(_arguments), do: {:error, :invalid_arguments}
+  defp normalize_arguments(_arguments, _tracker_settings), do: {:error, :invalid_arguments}
 
   defp normalize_method(method) when is_binary(method) do
     normalized = method |> String.trim() |> String.upcase()
@@ -86,22 +89,48 @@ defmodule SymphonyElixir.GitHub.AgentTool do
 
   defp normalize_method(_method), do: {:error, :invalid_method}
 
-  defp normalize_path(path) when is_binary(path) do
+  defp normalize_path(path, tracker_settings) when is_binary(path) and is_map(tracker_settings) do
     trimmed = String.trim(path)
 
-    if String.starts_with?(trimmed, "/") and not String.contains?(trimmed, ["://", "\n", "\r", <<0>>]) do
-      {:ok, trimmed}
+    with {:ok, repo} <- Client.repository_for_tool(tracker_settings),
+         true <- safe_path?(trimmed),
+         {:ok, issue_number} <- issue_number_from_path(trimmed, repo) do
+      {:ok, "/repos/#{encoded_repo(repo)}/issues/#{issue_number}"}
     else
-      {:error, :invalid_path}
+      _ -> {:error, :invalid_path}
     end
   end
 
-  defp normalize_path(_path), do: {:error, :invalid_path}
+  defp normalize_path(_path, _tracker_settings), do: {:error, :invalid_path}
 
   defp normalize_params(nil), do: {:ok, %{}}
-  defp normalize_params(params) when is_map(params), do: {:ok, params}
+  defp normalize_params(params) when is_map(params) and map_size(params) == 0, do: {:ok, %{}}
   defp normalize_params(_params), do: {:error, :invalid_params}
 
+  defp normalize_body(nil), do: :ok
+  defp normalize_body(_body), do: {:error, :invalid_body}
+
+  defp safe_path?(path) do
+    String.starts_with?(path, "/") and
+      not String.contains?(path, ["://", "%", "?", "#", "..", "//", "\\", "\n", "\r", <<0>>])
+  end
+
+  defp issue_number_from_path(path, repo) do
+    encoded = encoded_repo(repo)
+    pattern = ~r/^\/repos\/#{Regex.escape(encoded)}\/issues\/([1-9][0-9]*)$/
+
+    case Regex.run(pattern, path, capture: :all_but_first) do
+      [issue_number] -> {:ok, issue_number}
+      _ -> {:error, :invalid_issue_path}
+    end
+  end
+
+  defp encoded_repo(repo) do
+    repo
+    |> String.split("/", parts: 2)
+    |> Enum.map_join("/", fn segment -> URI.encode(segment, &URI.char_unreserved?/1) end)
+  end
+
   defp rest_response(status, body) do
     dynamic_tool_response(status in 200..299, encode_payload(%{"status" => status, "body" => body}))
   end
@@ -137,15 +166,19 @@ defmodule SymphonyElixir.GitHub.AgentTool do
   end
 
   defp tool_error_payload(:invalid_method) do
-    %{"error" => %{"message" => "`github_api.method` must be GET, POST, PATCH, PUT, or DELETE."}}
+    %{"error" => %{"message" => "`github_api.method` must be GET."}}
   end
 
   defp tool_error_payload(:invalid_path) do
-    %{"error" => %{"message" => "`github_api.path` must be a relative GitHub REST path."}}
+    %{"error" => %{"message" => "`github_api.path` must be the configured repository's issue path."}}
   end
 
   defp tool_error_payload(:invalid_params) do
-    %{"error" => %{"message" => "`github_api.params` must be a JSON object when provided."}}
+    %{"error" => %{"message" => "`github_api.params` must be null or an empty object."}}
+  end
+
+  defp tool_error_payload(:invalid_body) do
+    %{"error" => %{"message" => "`github_api.body` is not permitted."}}
   end
 
   defp tool_error_payload(:missing_github_token) do
diff --git a/elixir/lib/symphony_elixir/github/client.ex b/elixir/lib/symphony_elixir/github/client.ex
index 8bd63c1..34b53f2 100644
--- a/elixir/lib/symphony_elixir/github/client.ex
+++ b/elixir/lib/symphony_elixir/github/client.ex
@@ -17,6 +17,37 @@ defmodule SymphonyElixir.GitHub.Client do
     with {:ok, _settings} <- settings(tracker_settings), do: :ok
   end
 
+  @doc false
+  @spec repository_for_tool(map()) :: {:ok, String.t()} | {:error, term()}
+  def repository_for_tool(tracker_settings) when is_map(tracker_settings) do
+    provider = provider_settings(tracker_settings)
+    repo = resolve_setting(provider["repo"], System.get_env("GITHUB_REPO"))
+
+    cond do
+      not present_string?(repo) -> {:error, :missing_github_repo}
+      not valid_repo?(repo) -> {:error, :invalid_github_repo}
+      true -> {:ok, repo}
+    end
+  end
+
+  def repository_for_tool(_tracker_settings), do: {:error, :invalid_github_repo}
+
+  @doc false
+  @spec redact_tool_payload(term(), map() | nil) :: term()
+  def redact_tool_payload(payload, tracker_settings) do
+    token =
+      case tracker_settings do
+        settings when is_map(settings) ->
+          provider = provider_settings(settings)
+          resolve_setting(provider["token"], System.get_env("GITHUB_TOKEN"))
+
+        _ ->
+          nil
+      end
+
+    redact_value(payload, token)
+  end
+
   @spec secret_environment_names(map()) :: [String.t()]
   def secret_environment_names(tracker_settings) do
     provider = provider_settings(tracker_settings)
@@ -341,6 +372,18 @@ defmodule SymphonyElixir.GitHub.Client do
   defp valid_repo?(repo) when is_binary(repo), do: String.match?(repo, ~r/^[^\s\/]+\/[^\s\/]+$/)
   defp valid_repo?(_repo), do: false
 
+  defp redact_value(value, token) when is_binary(value) and is_binary(token) do
+    String.replace(value, token, "[REDACTED]")
+  end
+
+  defp redact_value(value, token) when is_list(value), do: Enum.map(value, &redact_value(&1, token))
+
+  defp redact_value(value, token) when is_map(value) do
+    Map.new(value, fn {key, item} -> {key, redact_value(item, token)} end)
+  end
+
+  defp redact_value(value, _token), do: value
+
   defp repository_issues_path(settings), do: "/repos/#{encoded_repo(settings.repo)}/issues"
 
   defp repository_issue_path(settings, issue_number),
diff --git a/elixir/mix.exs b/elixir/mix.exs
index f224c0e..aadf620 100644
--- a/elixir/mix.exs
+++ b/elixir/mix.exs
@@ -71,15 +71,15 @@ defmodule SymphonyElixir.MixProject do
     [
       {:bandit, "~> 1.8"},
       {:floki, ">= 0.30.0", only: :test},
-      {:lazy_html, ">= 0.1.0", only: :test},
+      {:lazy_html, "~> 0.1.13", only: :test},
       {:phoenix, "~> 1.8.0"},
       {:phoenix_html, "~> 4.2"},
-      {:phoenix_live_view, "~> 1.1.0"},
-      {:req, "~> 0.5"},
+      {:phoenix_live_view, "~> 1.1.36"},
+      {:req, ">= 0.6.0 and < 0.7.0"},
       {:jason, "~> 1.4"},
-      {:yaml_elixir, "~> 2.12"},
-      {:solid, "~> 1.2"},
-      {:ecto, "~> 3.13"},
+      {:yaml_elixir, "~> 2.13"},
+      {:solid, "~> 1.3"},
+      {:ecto, "~> 3.14"},
       {:burrito, "~> 1.5", only: :prod, runtime: false},
       {:credo, "~> 1.7", only: [:dev, :test], runtime: false},
       {:dialyxir, "~> 1.4", only: [:dev], runtime: false}
diff --git a/elixir/mix.lock b/elixir/mix.lock
index c8ef36e..dc82567 100644
--- a/elixir/mix.lock
+++ b/elixir/mix.lock
@@ -1,41 +1,41 @@
 %{
-  "bandit": {:hex, :bandit, "1.10.3", "1e5d168fa79ec8de2860d1b4d878d97d4fbbe2fdbe7b0a7d9315a4359d1d4bb9", [:mix], [{:hpax, "~> 1.0", [hex: :hpax, repo: "hexpm", optional: false]}, {:plug, "~> 1.18", [hex: :plug, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}, {:thousand_island, "~> 1.0", [hex: :thousand_island, repo: "hexpm", optional: false]}, {:websock, "~> 0.5", [hex: :websock, repo: "hexpm", optional: false]}], "hexpm", "99a52d909c48db65ca598e1962797659e3c0f1d06e825a50c3d75b74a5e2db18"},
+  "bandit": {:hex, :bandit, "1.16.0", "09cd0284e624c38ab8c8c4ef27dc129ef08aa1c99dfdd2784edff70fde3df0d0", [:mix], [{:hpax, "~> 1.1", [hex: :hpax, repo: "hexpm", optional: false]}, {:plug, "~> 1.18", [hex: :plug, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}, {:thousand_island, "~> 1.6", [hex: :thousand_island, repo: "hexpm", optional: false]}, {:websock, "~> 0.5", [hex: :websock, repo: "hexpm", optional: false]}], "hexpm", "e8257446de1a7e7d66751f8830a30edc2a360fba9ccffd4f59fe11a0ed45992d"},
   "bunt": {:hex, :bunt, "1.0.0", "081c2c665f086849e6d57900292b3a161727ab40431219529f13c4ddcf3e7a44", [:mix], [], "hexpm", "dc5f86aa08a5f6fa6b8096f0735c4e76d54ae5c9fa2c143e5a1fc7c1cd9bb6b5"},
   "burrito": {:hex, :burrito, "1.5.0", "d68ec01df2871f1d5bc603b883a78546c75761ac73c1bec1b7ae2cc74790fcd1", [:mix], [{:jason, "~> 1.4", [hex: :jason, repo: "hexpm", optional: false]}, {:req, ">= 0.5.0", [hex: :req, repo: "hexpm", optional: false]}, {:typed_struct, "~> 0.2.0 or ~> 0.3.0", [hex: :typed_struct, repo: "hexpm", optional: false]}], "hexpm", "3861abda7bffa733862b48da3e03df0b4cd41abf6fd24b91745f5c16d971e5fa"},
   "cc_precompiler": {:hex, :cc_precompiler, "0.1.11", "8c844d0b9fb98a3edea067f94f616b3f6b29b959b6b3bf25fee94ffe34364768", [:mix], [{:elixir_make, "~> 0.7", [hex: :elixir_make, repo: "hexpm", optional: false]}], "hexpm", "3427232caf0835f94680e5bcf082408a70b48ad68a5f5c0b02a3bea9f3a075b9"},
   "credo": {:hex, :credo, "1.7.16", "a9f1389d13d19c631cb123c77a813dbf16449a2aebf602f590defa08953309d4", [:mix], [{:bunt, "~> 0.2.1 or ~> 1.0", [hex: :bunt, repo: "hexpm", optional: false]}, {:file_system, "~> 0.2 or ~> 1.0", [hex: :file_system, repo: "hexpm", optional: false]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: false]}], "hexpm", "d0562af33756b21f248f066a9119e3890722031b6d199f22e3cf95550e4f1579"},
-  "date_time_parser": {:hex, :date_time_parser, "1.3.0", "6ba16850b5ab83dd126576451023ab65349e29af2336ca5084aa1e37025b476e", [:mix], [{:kday, "~> 1.0", [hex: :kday, repo: "hexpm", optional: false]}], "hexpm", "93c8203a8ddc66b1f1531fc0e046329bf0b250c75ffa09567ef03d2c09218e8c"},
-  "decimal": {:hex, :decimal, "2.3.0", "3ad6255aa77b4a3c4f818171b12d237500e63525c2fd056699967a3e7ea20f62", [:mix], [], "hexpm", "a4d66355cb29cb47c3cf30e71329e58361cfcb37c34235ef3bf1d7bf3773aeac"},
+  "date_time_parser": {:hex, :date_time_parser, "1.5.0", "b4dc6fafada8ca551b042e6a0edbdc85b7694ce84bdc3f38b1d2826ade49fbf3", [:mix], [{:kday, "~> 1.0", [hex: :kday, repo: "hexpm", optional: false]}], "hexpm", "6baf9886f604293cc88e2df536bd9cb3aecdc0596528aaa254b22ea66bbe9dc6"},
+  "decimal": {:hex, :decimal, "3.2.1", "32ac83ab7c5e4d6f023886f95c68679d867d688fda3b3ce943f1c02b7397773a", [:mix], [], "hexpm", "d965b1477e3265351fa10f545c318b057254873bee9b86b26e9ed5c474483c75"},
   "dialyxir": {:hex, :dialyxir, "1.4.7", "dda948fcee52962e4b6c5b4b16b2d8fa7d50d8645bbae8b8685c3f9ecb7f5f4d", [:mix], [{:erlex, ">= 0.2.8", [hex: :erlex, repo: "hexpm", optional: false]}], "hexpm", "b34527202e6eb8cee198efec110996c25c5898f43a4094df157f8d28f27d9efe"},
-  "ecto": {:hex, :ecto, "3.13.5", "9d4a69700183f33bf97208294768e561f5c7f1ecf417e0fa1006e4a91713a834", [:mix], [{:decimal, "~> 2.0", [hex: :decimal, repo: "hexpm", optional: false]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: true]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "df9efebf70cf94142739ba357499661ef5dbb559ef902b68ea1f3c1fabce36de"},
-  "elixir_make": {:hex, :elixir_make, "0.9.0", "6484b3cd8c0cee58f09f05ecaf1a140a8c97670671a6a0e7ab4dc326c3109726", [:mix], [], "hexpm", "db23d4fd8b757462ad02f8aa73431a426fe6671c80b200d9710caf3d1dd0ffdb"},
+  "ecto": {:hex, :ecto, "3.15.0", "d35a2e2b2cb3573fab7aa7c9e7b6db02a6e8e512c14811b6bf36fb21c0be42ba", [:mix], [{:decimal, "~> 3.0", [hex: :decimal, repo: "hexpm", optional: false]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: true]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "96b5880c69c37e842e0f7ab2dfdc971c60b80a499da8a7b335bd00d09cf74bb9"},
+  "elixir_make": {:hex, :elixir_make, "0.10.1", "f5a44ab6b48421de1c4fd33c147e22cd2f82fd86e8a9a4d24809d466cad63c5e", [:mix], [], "hexpm", "ce1eaa234bc87f0279718e793fd6f8ad35b4e8ee8d412329e3879eee8d40adba"},
   "erlex": {:hex, :erlex, "0.2.8", "cd8116f20f3c0afe376d1e8d1f0ae2452337729f68be016ea544a72f767d9c12", [:mix], [], "hexpm", "9d66ff9fedf69e49dc3fd12831e12a8a37b76f8651dd21cd45fcf5561a8a7590"},
   "file_system": {:hex, :file_system, "1.1.1", "31864f4685b0148f25bd3fbef2b1228457c0c89024ad67f7a81a3ffbc0bbad3a", [:mix], [], "hexpm", "7a15ff97dfe526aeefb090a7a9d3d03aa907e100e262a0f8f7746b78f8f87a5d"},
-  "finch": {:hex, :finch, "0.21.0", "b1c3b2d48af02d0c66d2a9ebfb5622be5c5ecd62937cf79a88a7f98d48a8290c", [:mix], [{:mime, "~> 1.0 or ~> 2.0", [hex: :mime, repo: "hexpm", optional: false]}, {:mint, "~> 1.6.2 or ~> 1.7", [hex: :mint, repo: "hexpm", optional: false]}, {:nimble_options, "~> 0.4 or ~> 1.0", [hex: :nimble_options, repo: "hexpm", optional: false]}, {:nimble_pool, "~> 1.1", [hex: :nimble_pool, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "87dc6e169794cb2570f75841a19da99cfde834249568f2a5b121b809588a4377"},
-  "fine": {:hex, :fine, "0.1.4", "b19a89c1476c7c57afb5f9314aed5960b5bc95d5277de4cb5ee8e1d1616ce379", [:mix], [], "hexpm", "be3324cc454a42d80951cf6023b9954e9ff27c6daa255483b3e8d608670303f5"},
+  "finch": {:hex, :finch, "0.25.0", "ce6203ff9464baf7d82e71b9568cf061ed640317e7e3449dac7601d220689d53", [:mix], [{:mime, "~> 1.0 or ~> 2.0", [hex: :mime, repo: "hexpm", optional: false]}, {:mint, "~> 1.8", [hex: :mint, repo: "hexpm", optional: false]}, {:nimble_options, "~> 0.4 or ~> 1.0", [hex: :nimble_options, repo: "hexpm", optional: false]}, {:nimble_pool, "~> 1.2.0", [hex: :nimble_pool, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "9fd9a2c47a9033f4d70fad6e7d656948c08bc6652699de20e609a5917c0bb0a5"},
+  "fine": {:hex, :fine, "0.2.0", "71d9ff9fa69a4167cff1f6e9fd3350ab8e45d26b52f484c6d6514194b594df02", [:mix], [], "hexpm", "6f69a9e8dadbfd017b27f611b000362870683ae65f28aec904f36ec4c5058db5"},
   "floki": {:hex, :floki, "0.38.0", "62b642386fa3f2f90713f6e231da0fa3256e41ef1089f83b6ceac7a3fd3abf33", [:mix], [], "hexpm", "a5943ee91e93fb2d635b612caf5508e36d37548e84928463ef9dd986f0d1abd9"},
-  "hpax": {:hex, :hpax, "1.0.3", "ed67ef51ad4df91e75cc6a1494f851850c0bd98ebc0be6e81b026e765ee535aa", [:mix], [], "hexpm", "8eab6e1cfa8d5918c2ce4ba43588e894af35dbd8e91e6e55c817bca5847df34a"},
-  "jason": {:hex, :jason, "1.4.4", "b9226785a9aa77b6857ca22832cffa5d5011a667207eb2a0ad56adb5db443b8a", [:mix], [{:decimal, "~> 1.0 or ~> 2.0", [hex: :decimal, repo: "hexpm", optional: true]}], "hexpm", "c5eb0cab91f094599f94d55bc63409236a8ec69a21a67814529e8d5f6cc90b3b"},
+  "hpax": {:hex, :hpax, "1.1.1", "0bc15ce09488186761fc6c54d080f80e6b6c11238757c6c668f245581fa0c86e", [:mix], [], "hexpm", "0eef23a72942a8959cd77f61ba681cf1f0a5c55082414d501a89cda411a86c78"},
+  "jason": {:hex, :jason, "1.4.5", "2e3a008590b0b8d7388c20293e9dcc9cf3e5d642fd2a114e4cbbb52e595d940a", [:mix], [{:decimal, "~> 1.0 or ~> 2.0 or ~> 3.0", [hex: :decimal, repo: "hexpm", optional: true]}], "hexpm", "b0c823996102bcd0239b3c2444eb00409b72f6a140c1950bc8b457d836b30684"},
   "kday": {:hex, :kday, "1.1.0", "64efac85279a12283eaaf3ad6f13001ca2dff943eda8c53288179775a8c057a0", [:mix], [{:ex_doc, "~> 0.21", [hex: :ex_doc, repo: "hexpm", optional: true]}], "hexpm", "69703055d63b8d5b260479266c78b0b3e66f7aecdd2022906cd9bf09892a266d"},
-  "lazy_html": {:hex, :lazy_html, "0.1.10", "ffe42a0b4e70859cf21a33e12a251e0c76c1dff76391609bd56702a0ef5bc429", [:make, :mix], [{:cc_precompiler, "~> 0.1", [hex: :cc_precompiler, repo: "hexpm", optional: false]}, {:elixir_make, "~> 0.9.0", [hex: :elixir_make, repo: "hexpm", optional: false]}, {:fine, "~> 0.1.0", [hex: :fine, repo: "hexpm", optional: false]}], "hexpm", "50f67e5faa09d45a99c1ddf3fac004f051997877dc8974c5797bb5ccd8e27058"},
+  "lazy_html": {:hex, :lazy_html, "0.1.17", "7968497b16ffaba238a5a0719359d99085d4a0c965219f085799672d190d3c46", [:make, :mix], [{:cc_precompiler, "~> 0.1", [hex: :cc_precompiler, repo: "hexpm", optional: false]}, {:elixir_make, "~> 0.9", [hex: :elixir_make, repo: "hexpm", optional: false]}, {:fine, "~> 0.2.0", [hex: :fine, repo: "hexpm", optional: false]}], "hexpm", "56e6e8f37d27dd2e24db5bbd7b604f9500cdcbda4a1436e0bfcd60f72c478d9f"},
   "mime": {:hex, :mime, "2.0.7", "b8d739037be7cd402aee1ba0306edfdef982687ee7e9859bee6198c1e7e2f128", [:mix], [], "hexpm", "6171188e399ee16023ffc5b76ce445eb6d9672e2e241d2df6050f3c771e80ccd"},
-  "mint": {:hex, :mint, "1.7.1", "113fdb2b2f3b59e47c7955971854641c61f378549d73e829e1768de90fc1abf1", [:mix], [{:castore, "~> 0.1.0 or ~> 1.0", [hex: :castore, repo: "hexpm", optional: true]}, {:hpax, "~> 0.1.1 or ~> 0.2.0 or ~> 1.0", [hex: :hpax, repo: "hexpm", optional: false]}], "hexpm", "fceba0a4d0f24301ddee3024ae116df1c3f4bb7a563a731f45fdfeb9d39a231b"},
-  "nimble_options": {:hex, :nimble_options, "1.1.1", "e3a492d54d85fc3fd7c5baf411d9d2852922f66e69476317787a7b2bb000a61b", [:mix], [], "hexpm", "821b2470ca9442c4b6984882fe9bb0389371b8ddec4d45a9504f00a66f650b44"},
-  "nimble_pool": {:hex, :nimble_pool, "1.1.0", "bf9c29fbdcba3564a8b800d1eeb5a3c58f36e1e11d7b7fb2e084a643f645f06b", [:mix], [], "hexpm", "af2e4e6b34197db81f7aad230c1118eac993acc0dae6bc83bac0126d4ae0813a"},
-  "phoenix": {:hex, :phoenix, "1.8.4", "0387f84f00071cba8d71d930b9121b2fb3645197a9206c31b908d2e7902a4851", [:mix], [{:bandit, "~> 1.0", [hex: :bandit, repo: "hexpm", optional: true]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: true]}, {:phoenix_pubsub, "~> 2.1", [hex: :phoenix_pubsub, repo: "hexpm", optional: false]}, {:phoenix_template, "~> 1.0", [hex: :phoenix_template, repo: "hexpm", optional: false]}, {:phoenix_view, "~> 2.0", [hex: :phoenix_view, repo: "hexpm", optional: true]}, {:plug, "~> 1.14", [hex: :plug, repo: "hexpm", optional: false]}, {:plug_cowboy, "~> 2.7", [hex: :plug_cowboy, repo: "hexpm", optional: true]}, {:plug_crypto, "~> 1.2 or ~> 2.0", [hex: :plug_crypto, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}, {:websock_adapter, "~> 0.5.3", [hex: :websock_adapter, repo: "hexpm", optional: false]}], "hexpm", "c988b1cd3b084eebb13e6676d572597d387fa607dab258526637b4e6c4c08543"},
-  "phoenix_html": {:hex, :phoenix_html, "4.3.0", "d3577a5df4b6954cd7890c84d955c470b5310bb49647f0a114a6eeecc850f7ad", [:mix], [], "hexpm", "3eaa290a78bab0f075f791a46a981bbe769d94bc776869f4f3063a14f30497ad"},
-  "phoenix_live_view": {:hex, :phoenix_live_view, "1.1.25", "abc1bdf7f148d7f9a003f149834cc858b24290c433b10ef6d1cbb1d6e9a211ca", [:mix], [{:igniter, ">= 0.6.16 and < 1.0.0-0", [hex: :igniter, repo: "hexpm", optional: true]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: true]}, {:lazy_html, "~> 0.1.0", [hex: :lazy_html, repo: "hexpm", optional: true]}, {:phoenix, "~> 1.6.15 or ~> 1.7.0 or ~> 1.8.0-rc", [hex: :phoenix, repo: "hexpm", optional: false]}, {:phoenix_html, "~> 3.3 or ~> 4.0", [hex: :phoenix_html, repo: "hexpm", optional: false]}, {:phoenix_template, "~> 1.0", [hex: :phoenix_template, repo: "hexpm", optional: false]}, {:phoenix_view, "~> 2.0", [hex: :phoenix_view, repo: "hexpm", optional: true]}, {:plug, "~> 1.15", [hex: :plug, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4.2 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "b8946e474799da1f874eab7e9ce107502c96ca318ed46d19f811f847df270865"},
-  "phoenix_pubsub": {:hex, :phoenix_pubsub, "2.2.0", "ff3a5616e1bed6804de7773b92cbccfc0b0f473faf1f63d7daf1206c7aeaaa6f", [:mix], [], "hexpm", "adc313a5bf7136039f63cfd9668fde73bba0765e0614cba80c06ac9460ff3e96"},
-  "phoenix_template": {:hex, :phoenix_template, "1.0.4", "e2092c132f3b5e5b2d49c96695342eb36d0ed514c5b252a77048d5969330d639", [:mix], [{:phoenix_html, "~> 2.14.2 or ~> 3.0 or ~> 4.0", [hex: :phoenix_html, repo: "hexpm", optional: true]}], "hexpm", "2c0c81f0e5c6753faf5cca2f229c9709919aba34fab866d3bc05060c9c444206"},
-  "plug": {:hex, :plug, "1.19.1", "09bac17ae7a001a68ae393658aa23c7e38782be5c5c00c80be82901262c394c0", [:mix], [{:mime, "~> 1.0 or ~> 2.0", [hex: :mime, repo: "hexpm", optional: false]}, {:plug_crypto, "~> 1.1.1 or ~> 1.2 or ~> 2.0", [hex: :plug_crypto, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4.3 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "560a0017a8f6d5d30146916862aaf9300b7280063651dd7e532b8be168511e62"},
-  "plug_crypto": {:hex, :plug_crypto, "2.1.1", "19bda8184399cb24afa10be734f84a16ea0a2bc65054e23a62bb10f06bc89491", [:mix], [], "hexpm", "6470bce6ffe41c8bd497612ffde1a7e4af67f36a15eea5f921af71cf3e11247c"},
-  "req": {:hex, :req, "0.5.17", "0096ddd5b0ed6f576a03dde4b158a0c727215b15d2795e59e0916c6971066ede", [:mix], [{:brotli, "~> 0.3.1", [hex: :brotli, repo: "hexpm", optional: true]}, {:ezstd, "~> 1.0", [hex: :ezstd, repo: "hexpm", optional: true]}, {:finch, "~> 0.17", [hex: :finch, repo: "hexpm", optional: false]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: false]}, {:mime, "~> 2.0.6 or ~> 2.1", [hex: :mime, repo: "hexpm", optional: false]}, {:nimble_csv, "~> 1.0", [hex: :nimble_csv, repo: "hexpm", optional: true]}, {:plug, "~> 1.0", [hex: :plug, repo: "hexpm", optional: true]}], "hexpm", "0b8bc6ffdfebbc07968e59d3ff96d52f2202d0536f10fef4dc11dc02a2a43e39"},
-  "solid": {:hex, :solid, "1.2.2", "615d3fb75e12b575d99976ca49f242b1e603f98489d30bf8634b5ab47d85e33f", [:mix], [{:date_time_parser, "~> 1.2", [hex: :date_time_parser, repo: "hexpm", optional: false]}, {:decimal, "~> 2.0", [hex: :decimal, repo: "hexpm", optional: false]}], "hexpm", "410d0af6c0cdfd9d58ed2d22158f4fb0733a49f7b59b8e3bdb26f05919ae38ae"},
-  "telemetry": {:hex, :telemetry, "1.3.0", "fedebbae410d715cf8e7062c96a1ef32ec22e764197f70cda73d82778d61e7a2", [:rebar3], [], "hexpm", "7015fc8919dbe63764f4b4b87a95b7c0996bd539e0d499be6ec9d7f3875b79e6"},
-  "thousand_island": {:hex, :thousand_island, "1.4.3", "2158209580f633be38d43ec4e3ce0a01079592b9657afff9080d5d8ca149a3af", [:mix], [{:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "6e4ce09b0fd761a58594d02814d40f77daff460c48a7354a15ab353bb998ea0b"},
+  "mint": {:hex, :mint, "1.12.1", "13d9b6b76f58d2e9798b3224e105c4594604b9ee8b02339996a26da217d8e823", [:mix], [{:castore, "~> 0.1.0 or ~> 1.0", [hex: :castore, repo: "hexpm", optional: true]}, {:hpax, "~> 1.1", [hex: :hpax, repo: "hexpm", optional: false]}], "hexpm", "8b988da21b966e2fc7dc7b0086909e23c571c499bf6225b5a6729e84e8e7f00c"},
+  "nimble_options": {:hex, :nimble_options, "1.2.0", "73e5c5fecb08e59f390e0f59c2320b585d72470dbdd9230a469e06881b9dd4a8", [:mix], [], "hexpm", "3a784a75ef9e407619c8c9e98239b1acd29216deb737044a8c1063e2671ce6d9"},
+  "nimble_pool": {:hex, :nimble_pool, "1.2.0", "7f7e19c4fc7e960ffd405b0bcaec73e29a96e249a806b386f57e18192f24fa4f", [:mix], [], "hexpm", "bc442e72578c21842589fa8e5886b6175fa5245fdbbad35fc08db277ac2b2c0d"},
+  "phoenix": {:hex, :phoenix, "1.8.19", "868e84c0cef2aef0ff6eeafd7ffa9c0f38efb2c56aedd18412fb31f3976ce1b9", [:mix], [{:bandit, "~> 1.0", [hex: :bandit, repo: "hexpm", optional: true]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: true]}, {:phoenix_pubsub, "~> 2.4", [hex: :phoenix_pubsub, repo: "hexpm", optional: false]}, {:phoenix_template, "~> 1.0", [hex: :phoenix_template, repo: "hexpm", optional: false]}, {:phoenix_view, "~> 2.0", [hex: :phoenix_view, repo: "hexpm", optional: true]}, {:plug, "~> 1.14", [hex: :plug, repo: "hexpm", optional: false]}, {:plug_cowboy, "~> 2.7", [hex: :plug_cowboy, repo: "hexpm", optional: true]}, {:plug_crypto, "~> 2.2", [hex: :plug_crypto, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}, {:websock_adapter, "~> 0.5", [hex: :websock_adapter, repo: "hexpm", optional: false]}], "hexpm", "58ceb37e1746ccadfef6f642832a316d4b14189e00b391f673f219d66848b1a9"},
+  "phoenix_html": {:hex, :phoenix_html, "4.4.0", "d4007bc52fee85af48c30a0d541a5b0590e4f1f12f2f9c227bb004620090c0e3", [:mix], [], "hexpm", "94832038da7ab8f86d4c0d36f7797a269fd06fe611f25c69f55108c075505228"},
+  "phoenix_live_view": {:hex, :phoenix_live_view, "1.1.36", "a9c788fe6fa67fde5a7bc7f1a06574e43c8c54a16a8d15d4426f0d45b7cfb454", [:mix], [{:igniter, ">= 0.6.16 and < 1.0.0-0", [hex: :igniter, repo: "hexpm", optional: true]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: true]}, {:lazy_html, "~> 0.1.0", [hex: :lazy_html, repo: "hexpm", optional: true]}, {:phoenix, "~> 1.6.15 or ~> 1.7.0 or ~> 1.8.0-rc", [hex: :phoenix, repo: "hexpm", optional: false]}, {:phoenix_html, "~> 3.3 or ~> 4.0", [hex: :phoenix_html, repo: "hexpm", optional: false]}, {:phoenix_template, "~> 1.0", [hex: :phoenix_template, repo: "hexpm", optional: false]}, {:phoenix_view, "~> 2.0", [hex: :phoenix_view, repo: "hexpm", optional: true]}, {:plug, "~> 1.15", [hex: :plug, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4.2 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "90d42e388540020669bc24b49b36a7622c7d7ecca72d7fafc773a06036018e41"},
+  "phoenix_pubsub": {:hex, :phoenix_pubsub, "2.4.1", "2ff3e7ba8b432120989870997b9adaefb76e1f63805554ab0b9e948987981f4b", [:mix], [], "hexpm", "352fba7a87bf61395b6e97da66944ad9b1bfe5459e5981039f60d68270bd9700"},
+  "phoenix_template": {:hex, :phoenix_template, "1.1.0", "b329582281b1e00e4dc664afd60ef5b489cbb356923caa3b1e00abe8651b9a18", [:mix], [{:phoenix_html, "~> 2.14.2 or ~> 3.0 or ~> 4.0", [hex: :phoenix_html, repo: "hexpm", optional: true]}], "hexpm", "eba70070de79b2c3501ef205a74a69f98ab352f3785aa15da9ed161f9fe0fd5d"},
+  "plug": {:hex, :plug, "1.20.6", "160b8ba7c925766937197b6b759c1f390ed9470276c6ff42fcfe7ef1d20343d8", [:mix], [{:mime, "~> 1.0 or ~> 2.0", [hex: :mime, repo: "hexpm", optional: false]}, {:plug_crypto, "~> 1.1.1 or ~> 1.2 or ~> 2.0", [hex: :plug_crypto, repo: "hexpm", optional: false]}, {:telemetry, "~> 0.4.3 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "180b1424d7e99a797c5d58e9c4b9a617da230ffb9ff39947f7d988e91e9903ce"},
+  "plug_crypto": {:hex, :plug_crypto, "2.2.1", "bd1d0358a2e2f5ffb818217e64c394f9d24ed191d862b7fa1bcce264ace2b8ea", [:mix], [], "hexpm", "4417ccbd8f85e627321cd07d2ab9c4b621f1fd883b9905af241f9b4b780b94b6"},
+  "req": {:hex, :req, "0.6.3", "7fe5e68792ff0546e45d5919104fa1764a13694cfe3e48c8a0f32ad051ae77e4", [:mix], [{:brotli, "~> 0.3.1", [hex: :brotli, repo: "hexpm", optional: true]}, {:ezstd, "~> 1.0", [hex: :ezstd, repo: "hexpm", optional: true]}, {:finch, "~> 0.21", [hex: :finch, repo: "hexpm", optional: false]}, {:jason, "~> 1.0", [hex: :jason, repo: "hexpm", optional: false]}, {:mime, "~> 2.0.6 or ~> 2.1", [hex: :mime, repo: "hexpm", optional: false]}, {:nimble_csv, "~> 1.0", [hex: :nimble_csv, repo: "hexpm", optional: true]}, {:plug, "~> 1.0", [hex: :plug, repo: "hexpm", optional: true]}], "hexpm", "e85b5c6c990e6c3f52bbba68e6f099118f2b8252825f96c7c3636b97a3de307d"},
+  "solid": {:hex, :solid, "1.5.3", "d7a15dd2e56d2a5f5880993d867db812a74d674f7cb9a6e3e6bee02f560dc22e", [:mix], [{:date_time_parser, "~> 1.2", [hex: :date_time_parser, repo: "hexpm", optional: false]}, {:decimal, ">= 3.2.1 and < 4.0.0-0", [hex: :decimal, repo: "hexpm", optional: false]}], "hexpm", "3ccb8d3d190a9f677c220ae3368b6cbb9ac4a051ee88d6e2148d78abd982de35"},
+  "telemetry": {:hex, :telemetry, "1.4.3", "d0333fa869361e6833d6ff8e806ff4d8553fe1332fcce0af86c7381951a1dc2f", [:rebar3], [], "hexpm", "17a63581cf2e832a238287f5fe6811e8ca1f333249f1376ad653164a3c4770d4"},
+  "thousand_island": {:hex, :thousand_island, "1.6.0", "d6ad7c2220c96a270cc8ca1586ec4d8bde648a4a3a53f003ce093f41beec0288", [:mix], [{:telemetry, "~> 0.4 or ~> 1.0", [hex: :telemetry, repo: "hexpm", optional: false]}], "hexpm", "4d4720470f091fc21a1311777c2ac66916c43621bffc068590c9f9bb3cd057a3"},
   "typed_struct": {:hex, :typed_struct, "0.3.0", "939789e3c1dca39d7170c87f729127469d1315dcf99fee8e152bb774b17e7ff7", [:mix], [], "hexpm", "c50bd5c3a61fe4e198a8504f939be3d3c85903b382bde4865579bc23111d1b6d"},
-  "websock": {:hex, :websock, "0.5.3", "2f69a6ebe810328555b6fe5c831a851f485e303a7c8ce6c5f675abeb20ebdadc", [:mix], [], "hexpm", "6105453d7fac22c712ad66fab1d45abdf049868f253cf719b625151460b8b453"},
-  "websock_adapter": {:hex, :websock_adapter, "0.5.9", "43dc3ba6d89ef5dec5b1d0a39698436a1e856d000d84bf31a3149862b01a287f", [:mix], [{:bandit, ">= 0.6.0", [hex: :bandit, repo: "hexpm", optional: true]}, {:plug, "~> 1.14", [hex: :plug, repo: "hexpm", optional: false]}, {:plug_cowboy, "~> 2.6", [hex: :plug_cowboy, repo: "hexpm", optional: true]}, {:websock, "~> 0.5", [hex: :websock, repo: "hexpm", optional: false]}], "hexpm", "5534d5c9adad3c18a0f58a9371220d75a803bf0b9a3d87e6fe072faaeed76a08"},
+  "websock": {:hex, :websock, "0.5.4", "52be7947723053313907f3405fa3dabf27ec1205893f6a1f2cfa94f11a62ad61", [:mix], [], "hexpm", "b448d8ccababb421a9757ac6b4e59a0acdd0952462cb7c0c1185f835b4d49bbe"},
+  "websock_adapter": {:hex, :websock_adapter, "0.7.2", "2a70852d206daa9e75669030e9be9622f8919ff1e558665b9844413f4f9b4d84", [:mix], [{:bandit, ">= 0.6.0", [hex: :bandit, repo: "hexpm", optional: true]}, {:plug, "~> 1.14", [hex: :plug, repo: "hexpm", optional: false]}, {:plug_cowboy, "~> 2.6", [hex: :plug_cowboy, repo: "hexpm", optional: true]}, {:roadrunner_plug, ">= 0.1.0", [hex: :roadrunner_plug, repo: "hexpm", optional: true]}, {:websock, "~> 0.5", [hex: :websock, repo: "hexpm", optional: false]}], "hexpm", "f9e80710008783864177c81e9d8418d05769ce10a26e9e538f5ed72e283f7358"},
   "yamerl": {:hex, :yamerl, "0.10.0", "4ff81fee2f1f6a46f1700c0d880b24d193ddb74bd14ef42cb0bcf46e81ef2f8e", [:rebar3], [], "hexpm", "346adb2963f1051dc837a2364e4acf6eb7d80097c0f53cbdc3046ec8ec4b4e6e"},
-  "yaml_elixir": {:hex, :yaml_elixir, "2.12.0", "30343ff5018637a64b1b7de1ed2a3ca03bc641410c1f311a4dbdc1ffbbf449c7", [:mix], [{:yamerl, "~> 0.10", [hex: :yamerl, repo: "hexpm", optional: false]}], "hexpm", "ca6bacae7bac917a7155dca0ab6149088aa7bc800c94d0fe18c5238f53b313c6"},
+  "yaml_elixir": {:hex, :yaml_elixir, "2.13.1", "61d47ba4d93731118ae9bd8f5c471979667f05f3fa2aaeb961aebb4932313dea", [:mix], [{:yamerl, "~> 0.10", [hex: :yamerl, repo: "hexpm", optional: false]}], "hexpm", "39744624c4521281e9ede8f5b8f7bf54654f874ec0626606ffe0f86e5c1e72b6"},
 }
diff --git a/elixir/test/symphony_elixir/app_server_test.exs b/elixir/test/symphony_elixir/app_server_test.exs
index 4b23aed..861b1de 100644
--- a/elixir/test/symphony_elixir/app_server_test.exs
+++ b/elixir/test/symphony_elixir/app_server_test.exs
@@ -1584,6 +1584,10 @@ defmodule SymphonyElixir.AppServerTest do
       assert argv_line =~ "cd "
       assert argv_line =~ remote_workspace
       assert argv_line =~ "unset LINEAR_API_KEY"
+      assert argv_line =~ "GITHUB_TOKEN"
+      assert argv_line =~ "GH_TOKEN"
+      assert argv_line =~ "GITHUB_ENTERPRISE_TOKEN"
+      assert argv_line =~ "GH_ENTERPRISE_TOKEN"
       assert argv_line =~ "exec "
       assert argv_line =~ "fake-remote-codex app-server"
 
diff --git a/elixir/test/symphony_elixir/github_adapter_test.exs b/elixir/test/symphony_elixir/github_adapter_test.exs
index 2475853..a482f3e 100644
--- a/elixir/test/symphony_elixir/github_adapter_test.exs
+++ b/elixir/test/symphony_elixir/github_adapter_test.exs
@@ -68,7 +68,8 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
 
     assert GitHubAdapter.execute_agent_tool(
              "github_api",
-             %{"method" => "GET", "path" => "/user"},
+             %{"method" => "GET", "path" => "/repos/octo/repo/issues/42"},
+             tracker_settings: settings,
              github_client: fn _method, _path, _params, _body, _opts ->
                {:ok, %{status: 200, body: %{"login" => "octocat"}}}
              end
@@ -247,27 +248,50 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
         "github_api",
         %{
           "method" => "post",
-          "path" => " /repos/octo/repo/issues/42/comments ",
-          "params" => %{"per_page" => 10},
-          "body" => %{"body" => "hello"}
+          "path" => "/repos/octo/repo/issues/42"
         },
         tracker_settings: tracker_settings,
+        github_client: fn _method, _path, _params, _body, _opts ->
+          flunk("mutation must not call the GitHub client")
+        end
+      )
+
+    assert response["success"] == false
+
+    response =
+      GitHubAgentTool.execute(
+        "github_api",
+        %{"method" => "get", "path" => " /repos/octo/repo/issues/42 ", "params" => nil},
+        tracker_settings: tracker_settings,
         github_client: fn method, path, params, body, opts ->
           send(test_pid, {:github_tool_called, method, path, params, body, opts})
-          {:ok, %{status: 201, body: %{"id" => 9}}}
+          {:ok, %{status: 200, body: %{"id" => 9, "token_echo" => "test-token"}}}
         end
       )
 
-    assert_received {:github_tool_called, "POST", "/repos/octo/repo/issues/42/comments", %{"per_page" => 10}, %{"body" => "hello"}, [tracker_settings: ^tracker_settings]}
-
     assert response["success"] == true
-    assert Jason.decode!(response["output"]) == %{"status" => 201, "body" => %{"id" => 9}}
+    assert Jason.decode!(response["output"]) == %{"status" => 200, "body" => %{"id" => 9, "token_echo" => "[REDACTED]"}}
+    assert_received {:github_tool_called, "GET", "/repos/octo/repo/issues/42", %{}, nil, [tracker_settings: ^tracker_settings]}
     assert response["contentItems"] == [%{"type" => "inputText", "text" => response["output"]}]
 
+    empty_params =
+      GitHubAgentTool.execute(
+        "github_api",
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42", "params" => %{}},
+        tracker_settings: tracker_settings,
+        github_client: fn _method, _path, params, _body, _opts ->
+          assert params == %{}
+          {:ok, %{status: 200, body: %{}}}
+        end
+      )
+
+    assert empty_params["success"]
+
     failure =
       GitHubAgentTool.execute(
         "github_api",
         %{"method" => "GET", "path" => "/repos/octo/repo/issues/404"},
+        tracker_settings: tracker_settings,
         github_client: fn _method, _path, _params, _body, _opts ->
           {:ok, %{status: 404, body: %{"message" => "Not Found"}}}
         end
@@ -282,15 +306,21 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
 
     Enum.each(
       [
-        %{"method" => "GET", "path" => "https://api.github.com/user"},
-        %{"method" => "GET", "path" => "/user", "params" => false},
-        %{"path" => "/user"}
+        %{"method" => "GET", "path" => "https://api.github.com/repos/octo/repo/issues/42"},
+        %{"method" => "GET", "path" => "/repos/other/repo/issues/42"},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/../42"},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/%34%32"},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42?x=1"},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42", "params" => %{"per_page" => 10}},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42", "body" => %{"x" => 1}},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42", "params" => false}
       ],
       fn arguments ->
         invalid =
           GitHubAgentTool.execute(
             "github_api",
             arguments,
+            tracker_settings: tracker_settings(),
             github_client: fn _method, _path, _params, _body, _opts ->
               flunk("invalid github_api arguments should not call the client")
             end
@@ -309,6 +339,7 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
     Enum.each(
       [
         "not-an-object",
+        %{"method" => nil, "path" => "/repos/octo/repo/issues/42"},
         %{"method" => "GET", "path" => 123}
       ],
       fn arguments ->
@@ -316,6 +347,7 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
           GitHubAgentTool.execute(
             "github_api",
             arguments,
+            tracker_settings: tracker_settings(),
             github_client: fn _method, _path, _params, _body, _opts ->
               flunk("malformed github_api arguments should not call the client")
             end
@@ -328,7 +360,8 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
     malformed_response =
       GitHubAgentTool.execute(
         "github_api",
-        %{"method" => "GET", "path" => "/user"},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42"},
+        tracker_settings: tracker_settings(),
         github_client: fn _method, _path, _params, _body, _opts ->
           {:ok, %{status: "not-an-integer", body: %{}}}
         end
@@ -346,7 +379,8 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
         failure =
           GitHubAgentTool.execute(
             "github_api",
-            %{"method" => "GET", "path" => "/user"},
+            %{"method" => "GET", "path" => "/repos/octo/repo/issues/42"},
+            tracker_settings: tracker_settings(),
             github_client: fn _method, _path, _params, _body, _opts ->
               {:error, reason}
             end
@@ -361,7 +395,8 @@ defmodule SymphonyElixir.GitHub.AdapterTest do
     non_json_body =
       GitHubAgentTool.execute(
         "github_api",
-        %{"method" => "GET", "path" => "/user"},
+        %{"method" => "GET", "path" => "/repos/octo/repo/issues/42"},
+        tracker_settings: tracker_settings(),
         github_client: fn _method, _path, _params, _body, _opts ->
           {:ok, %{status: 200, body: self()}}
         end
diff --git a/elixir/test/symphony_elixir/dependency_security_test.exs b/elixir/test/symphony_elixir/dependency_security_test.exs
new file mode 100644
index 0000000..bb818b8
--- /dev/null
+++ b/elixir/test/symphony_elixir/dependency_security_test.exs
@@ -0,0 +1,39 @@
+defmodule SymphonyElixir.DependencySecurityTest do
+  use ExUnit.Case, async: true
+
+  import Phoenix.LiveViewTest
+
+  test "YamlElixir bounds nested anchor expansion" do
+    yaml = """
+    foo: &foo
+      bar: [a, a, a, a, a, a, a, a, a]
+    baz:
+      <<: *foo
+    """
+
+    assert {:error, %YamlElixir.ParsingError{type: :max_nodes_exceeded}} =
+             YamlElixir.read_from_string(yaml, merge_anchors: true, max_nodes: 10)
+  end
+
+  test "Phoenix dynamic_tag rejects attacker-controlled tag syntax" do
+    assert_raise ArgumentError, ~r/expected dynamic_tag name to be safe HTML/, fn ->
+      render_component(&Phoenix.Component.dynamic_tag/1, tag_name: "div onerror=alert(1)")
+    end
+  end
+
+  test "Decimal rejects oversized exponents and rounding places" do
+    assert :error = Decimal.parse("1e1000000")
+
+    assert_raise Decimal.Error, ~r/places outside the exponent range/, fn ->
+      Decimal.round(Decimal.new("1.5"), -10_000_000)
+    end
+  end
+
+  test "resolved dependency versions include security-fixed releases" do
+    assert Application.spec(:decimal, :vsn) == ~c"3.2.1"
+    assert Application.spec(:ecto, :vsn) == ~c"3.15.0"
+    assert Application.spec(:lazy_html, :vsn) == ~c"0.1.17"
+    assert Application.spec(:phoenix_live_view, :vsn) == ~c"1.1.36"
+    assert Application.spec(:yaml_elixir, :vsn) == ~c"2.13.1"
+  end
+end

```
