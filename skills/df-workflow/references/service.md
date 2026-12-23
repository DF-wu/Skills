# Service authoring

In `DF-wu/myServices`, “create a service” means prepare `<service>/docker-compose.yml`, `<service>/README.md`, and, only if useful, a safe `<service>/.env.example`. Stop at the requested source change. It does not mean publish, deploy, or run a trial instance. Follow current repository instructions; these defaults are not a template for unrelated projects.

## Choose what will run

Read neighboring definitions for conventions, then check the official image and upstream documentation for supported versions, architecture, environment names, listening ports, persistent directories, and required dependencies. Verify that the documented features exist in the selected image variant. If a target fact cannot be checked within scope, state what must be verified before deployment rather than inventing a value.

Default to the official image’s `latest` tag. Retain a required upstream variant or an explicit owner exception. Don’t introduce pins, digests, or a variable for overriding the image. Recording which build was tested is different from pinning the definition.

Use one container when sufficient. Prefer maintained native functionality. If the published image lacks a requirement, check supported variants and configuration first. Only propose a minimal derived layer for a demonstrated gap, and obtain approval before adding it. Avoid unnecessary source mounts, versioned staging trees, proxies, init services, and build steps.

## Fit the target without changing it

Check conflicts on the intended host, including bind address, port, and protocol, using authorized evidence. Leave internal-only listeners unpublished. For a shared dependency, confirm supported versions, network reachability, authentication requirements, and data isolation. A matching service name alone does not establish compatibility. If the shared database is too old, report the mismatch; don’t silently upgrade it or create a second database.

Mount only directories that need persistence or explicit configuration. Place new host data under `/mnt/appdata/<service>/` on the target host. Preserve existing paths, names, UID/GID, and data. Don’t let a new empty mount hide existing state. If the process cannot write, establish the expected identity and ownership; don’t mask the failure with root, broad permissions, or a replacement directory.

## Trace configuration to the consumer

For Portainer, map each required stack variable explicitly to the application’s documented environment key or other supported input. Don’t assume a neighboring `.env` is loaded. For Arcane, check how the actual stack merges sources and resolves precedence. If a default and a supplied value compete, use distinct dummy values to show which wins where possible. Local Compose rendering alone cannot establish manager behavior.

Keep public files generic. Document variable names, purpose, required status, and safe defaults. Use obvious placeholders, never real credentials, private addresses, host inventory, or copied production configuration. Omit an example file that adds nothing to the README.

## Validate without starting anything

From the service directory in an isolated dummy environment, adapt this example to the actual required keys. Use only synthetic inputs and a definition that does not reference live files:

```sh
env -i PATH="$PATH" APP_MODE=example APP_PORT=18080 docker compose --env-file /dev/null -f docker-compose.yml config --quiet
```

For a mapping check, omit `--quiet` and inspect the rendered dummy configuration for the expected consumer key, mounts, networks, and published ports. A missing required input should fail rather than render an unusable service. Do not create, pull, or start anything, even for testing. Report static validation separately from untested runtime behavior.

Write the README as a short operator recipe: explain the service, prerequisites, data ownership, and necessary connectivity; show where to supply each variable and how to validate with dummy inputs. Describe the expected first useful result and how to recognize a failed setup. For a separately authorized deployment, describe syncing from Git through the owning Portainer or Arcane instance, verifying persistence, and recovering the prior configuration. Never edit a manager’s checkout. See [Delivery](delivery.md) for runtime boundaries.
