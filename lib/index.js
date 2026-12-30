import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';

export const name = 'pcb-draw-skill';
export const PACKAGE_NAME = 'dsh-pcb-draw-skill';

/**
 * Resolve the packaged Skill root from the installed npm identity anchored at
 * the DSH profile, so the directory is never guessed from baseUrl.
 */
export function resolvePcbDrawSkillRoot(profileBaseUrl) {
  if (!profileBaseUrl) {
    throw new Error('pcb-draw-skill: missing DSH profile baseUrl for package resolution');
  }
  let manifestPath;
  try {
    manifestPath = createRequire(profileBaseUrl).resolve(`${PACKAGE_NAME}/package.json`);
  } catch (error) {
    throw new Error(
      `pcb-draw-skill: cannot resolve ${PACKAGE_NAME}/package.json from the DSH profile`,
      { cause: error },
    );
  }
  return join(dirname(manifestPath), 'skills');
}
