---
title: Test-Driven Development of a Vue Counter
diataxis: Tutorial
domain: developer-tools-practices
topic: test-automation
source: DEV.to Tech News
source_url: https://dev.to/concentrationcode/how-to-tdd-in-vuejs-5efo
date: '2026-12-29'
keywords:
- knowledge-base
- test-automation
- developer-tools-practices
- tutorials
---
# Test-Driven Development of a Vue Counter

This tutorial applies the article's red-green-refactor counter exercise. It uses button-driven integration tests so the tests exercise visible behavior instead of depending on component internals.

## 1. Create the project and test runner

```bash
npm create vue@latest
cd tdd-project
```

Choose TypeScript, ESLint, and Vitest when prompted. Add a watch script to `package.json`:

```json
{
  "scripts": {
    "test:unit:watch": "vitest watch"
  }
}
```

Run `npm run test:unit:watch`.

## 2. Write the first failing test

Create `src/components/__tests__/Counter.spec.js`:

```js
import { describe, it, expect } from "vitest";
import { mount } from "@vue/test-utils";
import Counter from "../Counter.vue";

describe("Counter", () => {
  it("renders and increments the visible count", async () => {
    const wrapper = mount(Counter);
    expect(wrapper.text()).toContain("Current counter value: 0");

    await wrapper.get("button.increment").trigger("click");
    expect(wrapper.text()).toContain("Current counter value: 1");
  });
});
```

Run the test before implementing the component. The initial failure is the **red** step: it proves the test can detect missing behavior.

## 3. Implement the smallest passing component

Create `src/components/Counter.vue`:

```vue
<template>
  <div>
    <div>Current counter value: {{ counter }}</div>
    <button class="increment" @click="increment">+</button>
    <button class="decrement" @click="decrement">-</button>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";

const counter = ref(0);

function increment() {
  counter.value += 1;
}

function decrement() {
  counter.value -= 1;
}
</script>
```

Run the test again. Rendering and the increment now pass, completing the **green** step.

## 4. Add the decrement case and refactor

Add a second test that clicks `button.decrement` twice and expects `-2`. Implement only enough code to make it pass, then refactor names and structure while keeping the tests green. Repeat the cycle for reset, disabled buttons, or other behavior.

The source article also discusses mocking computed properties. Prefer testing through props, emitted events, or visible output where possible; module mocks of Vue internals can become brittle across Vue and test-runner versions.

## References

- [DEV.to article: How to TDD in Vue.js](https://dev.to/concentrationcode/how-to-tdd-in-vuejs-5efo)
- [Vue Test Utils documentation](https://test-utils.vuejs.org/)
- [Vitest documentation](https://vitest.dev/)
