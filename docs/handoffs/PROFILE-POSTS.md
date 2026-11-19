# PROFILE-POSTS handoff
Files: apps/client/src/profile/ProfilePostTile.tsx (new); apps/client/app/(tabs)/profile.tsx (posts grid, "Posts · N" heading, columns by width, removed unused BitePhoto/Pressable imports).
Checks: typecheck pass; lint 0 errors (25 pre-existing warnings); npm test 132/132 pass.
Not run: manual visual check at 390 px / tablet, Day/Night.
Notes: grid uses width % (48% / 31.5%) with gap 10; owner lock shown when not in preview.
