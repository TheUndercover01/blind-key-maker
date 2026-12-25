#!/bin/sh
# The robot arm model (Apache-2.0) from Google DeepMind's MuJoCo Menagerie, at the commit used here.
set -e; mkdir -p third_party; cd third_party
git clone --filter=blob:none --no-checkout https://github.com/google-deepmind/mujoco_menagerie menagerie; cd menagerie
git sparse-checkout set franka_emika_panda; git checkout 0b8773ab17a2472e819ac366cd9f73d4df352435
