# External Skill and Tool Vetting

## Resolve the real source first

- Open every link in the post or message the user shared, not only the headline link, and follow short links to their final destination before judging anything.

- Treat a link that lands on a 404 page, an organisation page or a user profile as unresolved, then find the intended repository by its exact name before reporting stars, activity or cost.

- Report a link as dead or truncated when it cannot be resolved, and keep it separate from projects you did verify.

- Check star counts, last update and licence on the repository page itself, and flag any gap between the post claim and the repository numbers.

## Check fit before enthusiasm

- Read the repository file list and install instructions, and name what the item actually is, such as a compiled binary, a Markdown only skill, a plugin for another agent, or a hosted service.

- Check which products the item supports, and say plainly when it targets Claude Code, Codex or Cursor but not Muse.

- Check cost in full, including paid tiers, required API keys, accounts the user must create, and any login method the setup depends on.

- Check what the item would change, and call out when its steps rewrite identity, memory, standing rules or other root files.

- Compare the item against what the user already has working, and say when it mostly rebuilds an existing setup instead of adding a capability.

## Give one verdict

- Lead with one verdict of install, borrow the method only, or skip, and give the two or three reasons that decide it.

- Separate borrowable methods from the install itself, so a useful check or workflow can be adopted without taking the whole package.

- Warn before asking for approval that user approval may not clear a system security check, and never present approval as a guarantee that an install will go through.

- Install only after the user approves the specific item, and stop at the first security block without retrying the same install another way.

## When an install is blocked

- Say once where it stopped, that the block is not a missing approval, and that you have no key to lift it.

- Offer a working alternative in the same reply, such as a method already available or a small tool you build yourself with tools already on hand.

- Build and test the alternative when the user accepts it, and deliver its real output rather than a description of the blocked item.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with the Custom Connectors and MCPs skill (internal platform path, not published with this repo), or build a custom connector.

## Websites

- [GitHub](https://github.com/) for the repository itself, its file list, releases, licence and issue history. Carry the exact repository path into `browser.browse` or `browser.open` and verify claims there rather than in the post that linked it.

## Alternatives for better results

- Prefer an official compiled release over an instruction heavy repository when both give the same capability, since releases install cleaner and are easier to test.

- Test a candidate on one small real task and report the measured result before recommending wider use.
