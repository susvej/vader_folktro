# Source this: SSH to gitlab.com with the deploy key in $GITLAB_DEPLOY_KEY.
# The host key is pinned (https://docs.gitlab.com/user/gitlab_com/).
ssh_dir=$(mktemp -d)
(umask 077 && printf '%s\n' "${GITLAB_DEPLOY_KEY:?secret GITLAB_DEPLOY_KEY is missing}" | tr -d '\r' > "$ssh_dir/key")
echo 'gitlab.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAfuCHKVTjquxvt6CM6tdG4SLp1Btn/nOeHHE5UOzRdf' > "$ssh_dir/known_hosts"
export GIT_SSH_COMMAND="ssh -i $ssh_dir/key -o IdentitiesOnly=yes -o UserKnownHostsFile=$ssh_dir/known_hosts -o StrictHostKeyChecking=yes"
