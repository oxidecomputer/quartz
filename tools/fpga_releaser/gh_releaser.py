# create a release with image-name-TIMESTAMP?
# push up logs, binary, docs and readme
from ghapi.all import GhApi
from pathlib import Path
import tempfile


def do_gh_release(api: GhApi, info, skip_mods=False):
    if skip_mods:
        info.add_build_sha(info.gh_build_sha or "unknown")
        info.add_release_url('None: gh release was skipped')
        return

    applicable_hcvs = '-' + ''.join(info.applicable_hcvs) if info.applicable_hcvs else ''
    name = f"{info.name}{applicable_hcvs}-{info.timestamp}"
    tag_name = name

    body = f"FPGA release for {info.name}{applicable_hcvs} made on {info.timestamp} UTC"
    # TODO: should we add something about timing failure here?
    # TODO: info about this being a locally generated file?

    if info.gh_build_sha == "":
        # Built locally? Or not from a GH release
        sha = api.git.get_ref("heads/main")["object"].get("sha")
    else:
        sha = info.gh_build_sha

    info.add_build_sha(sha)  # in case local build

    # Create a tag
    api.git.create_tag(tag_name, body, sha, "commit")

    # Stick the release files somewhere temporary
    with tempfile.TemporaryDirectory() as temp_dir:
        files = info.materialize_relevant_files(temp_dir)
        full_files = [Path(temp_dir) / Path(x) for x in files]
        # Create a Release
        rel = api.create_release(tag_name,sha,name,body, files=full_files)
        # html_url is the release page; 'url' is the REST endpoint, which is
        # no use as a link in the README.
        info.add_release_url(rel.get('html_url'))
    