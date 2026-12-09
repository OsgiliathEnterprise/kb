---
title: 'Spring + Compose HTML: Typed Server-Side Rendering with Kotlin/Wasm Hydration'
diataxis: Explanation
domain: backend-engineering
topic: http-frameworks
source: Spring Blog
source_url: https://spring.io/blog/2026/12/08/fullstack-rendering-with-spring-and-compose-html
date: 2026-12-08
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- explanations
---
# Spring + Compose HTML: Typed Server-Side Rendering with Kotlin/Wasm Hydration

## Overview

`spring-compose-html` (Sébastien Deleuze, experimental, Dec 2026) is a Spring MVC/WebFlux integration for JetBrains' **Compose HTML Early Access Preview**. It renders typed `@Composable` Kotlin functions as complete HTML documents on the server, with **optional client-side hydration via Kotlin/Wasm** (now stable in Kotlin 2.5) or Kotlin/JS. The rest of the application can stay in Java — components are Kotlin, controllers/services/repositories can be anything the JVM runs.

It positions itself against three incumbent options:

| Alternative | What Compose HTML replaces it with |
|---|---|
| Thymeleaf / FreeMarker / JMustache | Compiled Kotlin functions — no template parsed or expression language evaluated at runtime |
| Vaadin (fullstack UI framework) | Islands architecture — interactivity only where needed |
| REST API + React/Angular SPA | One project, one language, no separate frontend build |

Architecturally it borrows from **Astro Islands** and **Next.js SSR**: server renders the whole page, browser displays it immediately, only interactive "islands" are hydrated.

## Why it matters: template injection immunity

Because pages are regular Kotlin functions compiled at build time, there is **no runtime template parsing and no expression-language evaluation** — the two attack surfaces behind most server-side template injection (SSTI) CVEs in Thymeleaf/FreeMarker-style engines. Components only receive typed parameters (misspelled property = compile error), and text/attribute values are HTML-escaped by default. Immunity is by construction, not by escaping discipline.

Performance: with no template to interpret, Compose HTML renders roughly **5x–10x more pages/second** than Thymeleaf 3.1.5 / JMustache 1.16 equivalents in the JMH benchmark (todo page listing 10 todos), depending on whether the compile-time lowering plugin is applied.

## Core rendering model

Server-side rendering with Spring MVC — a `composeDocument` function returns a `ComposeHtmlView`; no view names, no template files, no `Map` model:

```kotlin
@Controller
class TodoController(private val repository: TodoRepository) {
    @GetMapping("/")
    fun page(): ComposeHtmlView {
        val todos = repository.findAll()
        return composeDocument {
            Html(attrs = { lang("en") }) {
                Head {
                    Title { Text("Todos") }
                    Style(TodoStyles)
                }
                Body {
                    H1 { Text("Todos (${todos.size})") }
                    Ul(attrs = { classes(TodoStyles.list) }) {
                        todos.forEach { todo -> Li { Text(todo.title) } }
                    }
                }
            }
        }
    }
}

object TodoStyles : StyleSheet() {
    val list by style {
        padding(0.px)
        color(Color("#2f6f5e"))
    }
}
```

Styles are typed too (`StyleSheet`), not string CSS. Plain HTML forms posted back to controllers handle actions — zero JavaScript/Wasm for non-interactive pages.

## Islands + hydration

`HydrationRoot` marks a shared component as an island; it renders the component's HTML plus its serialized initial state. The browser entry point (Kotlin/Wasm) calls `hydrateRoot` with the *same* component, deserializes the state and attaches event handlers to the already-rendered DOM instead of re-rendering:

```kotlin
// server side
HydrationRoot(count ?: 0, Int::toString, hydrationId = "counter") { Counter(it) }
Script(attrs = { type(ScriptType.Module); src("/counter.js") })

// browser entry point (Kotlin/Wasm)
fun main() {
    hydrateRoot(String::toInt, hydrationId = "counter") {
        Counter(it) { count -> window.history.replaceState(null, "", "?count=$count") }
    }
}
```

Reactivity is standard Compose: `mutableStateOf` + `remember`; `count++` triggers recomposition of only the composables reading `count` — no manual DOM, no whole-page diffing. Side effects (e.g. opening an `EventSource` for server-sent live updates) go in `DisposableEffect` with an `onDispose` cleanup, because composables can re-execute at any recomposition.

### Three-module Gradle layout (with hydration)

1. `shared` — Kotlin Multiplatform library (`jvm` + `wasmJs` targets) with the Compose compiler plugin; deps: `androidx.compose.runtime:runtime`, `org.jetbrains.compose.html.eap:html-core-eap`, `org.jetbrains.compose.html:kotlinx-browser-common-subset`. Holds the components.
2. `server` — Spring Boot app depending on `shared` + `spring-compose-html-webmvc` (or `-webflux`); serves the frontend bundle as static resources.
3. `frontend` — Kotlin/Wasm browser app depending on `shared`; `main()` calls `hydrateRoot`; packaged with `wasmJsBrowserDistribution`.

Key build configuration:

```kotlin
plugins {
    id("org.jetbrains.kotlin.plugin.compose") version "2.4.21"
    id("org.jetbrains.compose.html.lowering") version "0.0.2+dev8" // optional: compile-time lowering, faster rendering
}
// repositories: google() for Compose runtime,
// https://packages.jetbrains.team/maven/p/cmp/dev for Compose HTML EAP artifacts
```

## Trade-offs and constraints (measured, Compose HTML 0.0.2+dev8)

- **Wasm/JS payload ≈176 KB gzipped** for the hydration-islands example, ~86% of it infrastructure (Compose runtime + Kotlin stdlib), ~14% app-specific; cached across pages. Pages without islands ship **no** JS/Wasm at all.
- Libraries are **not published yet** — build locally with `./gradlew publishToMavenLocal`, dependency `org.springframework.experimental:spring-compose-html-webmvc:0.1.0-SNAPSHOT`.
- Experimental on an EAP: APIs will evolve. Spring will consider upstreaming into Spring Framework once Compose HTML exits EAP.
- Composable functions/lambdas must be written in Kotlin; from Java, call a Kotlin `@file:JvmName("TodoPage") fun todoView(...): View` and keep controllers in Java (mixed `src/main/java` + `src/main/kotlin` in one Gradle module).
- Hot reload: `spring-boot-devtools` + Gradle continuous build (`./gradlew -t :shared:classes`); for hydration setups set `kotlin.jvm.addClassesVariant=true` so devtools watches the `shared` classes directory instead of its JAR.
- Single typed language both sides removes cross-language drift (no OpenAPI→TypeScript type generation to keep in sync); `kotlinx-browser` provides typed bindings for DOM/`fetch`/`WebSocket`/`localStorage`.

## When to consider it

Server-driven pages with pockets of interactivity, teams already on JVM/Kotlin wanting to kill a separate frontend project, or security-sensitive apps where SSTI immunity is a differentiator. Not yet for: greenfield JS teams (176 KB of foreign infrastructure), or anyone needing a stable published API today.

## Diagram

See [rendering-and-hydration flow](spring-compose-html-rendering-flow.svg): server render → immediate paint → island hydration.

## References

- [Fullstack rendering with Spring and Compose HTML — Spring Blog, Sébastien Deleuze](https://spring.io/blog/2026/12/08/fullstack-rendering-with-spring-and-compose-html)
- [sdeleuze/spring-compose-html — GitHub repository and examples](https://github.com/sdeleuze/spring-compose-html)
- [Exploring Compose HTML for Server-Side Rendering — JetBrains Kotlin blog](https://blog.jetbrains.com/kotlin/2026/08/exploring-compose-html-for-server-side-rendering/)
