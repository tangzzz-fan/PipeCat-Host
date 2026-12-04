import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import Ajv2020 from "ajv/dist/2020";
import { describe, expect, it } from "vitest";

import { personaFromUnknown, type Persona } from "@/lib/persona";

const root = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const schema = JSON.parse(
  readFileSync(join(root, "shared", "persona.schema.json"), "utf8"),
);
const seed = JSON.parse(
  readFileSync(join(root, "shared", "seeds", "xiaocheng.json"), "utf8"),
);

describe("persona contract", () => {
  it("validates the seed persona and parses it into the Web type", () => {
    const ajv = new Ajv2020({ allErrors: true });
    const validate = ajv.compile(schema);
    expect(validate(seed)).toBe(true);
    const persona: Persona = personaFromUnknown(seed);
    expect(persona.id).toBe("xiaocheng");
    expect(persona.name).toBe("小澄");
    expect(persona.greeting).toBe("你好，我是小澄。今天想聊点什么？");
  });
});
