---
title: 'Maven in Java: POM, Dependencies, and Build Lifecycle'
diataxis: Tutorial
domain: programming
topic: java
source: DEV.to Tech News
source_url: https://dev.to/abimanyu_p_9e75124634d2a4/maven-in-java-4c0p
date: '2026-12-30'
keywords:
- knowledge-base
- java
- programming
- tutorials
---
# Maven in Java: POM, Dependencies, and Build Lifecycle

Apache Maven automates the Java build lifecycle and manages external libraries through a `pom.xml` file. The DEV.to article introduces the same model: compile source, resolve dependencies, run tests, package artifacts, and install the result in a local repository.

## 1. The POM is the project description

`pom.xml` (Project Object Model) contains the project coordinates, dependencies, plugins, properties, and build configuration. Maven reads it from the current directory before executing a goal or lifecycle phase.

A minimal POM needs `modelVersion`, `groupId`, `artifactId`, and `version`:

```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.example</groupId>
  <artifactId>StudentManagement</artifactId>
  <version>1.0</version>

  <dependencies>
    <dependency>
      <groupId>org.postgresql</groupId>
      <artifactId>postgresql</artifactId>
      <version>42.7.5</version>
    </dependency>
  </dependencies>
</project>
```

The dependency version above is the article's example, not a recommendation to pin that release indefinitely. In a real project, choose a supported driver version and use parent POMs or BOMs where appropriate.

## 2. Standard project layout

```text
StudentManagement/
├── pom.xml
└── src/
    ├── main/
    │   ├── java/com/example/Main.java
    │   └── resources/
    └── test/java/
```

- `src/main/java`: application source code.
- `src/main/resources`: configuration and other runtime resources.
- `src/test/java`: test source code.
- `target`: generated build output; Maven's `clean` phase removes it.

## 3. Compile, test, package, and install

Run these commands from the directory containing `pom.xml`:

```bash
mvn --version
mvn compile
mvn test
mvn package
mvn clean install
mvn dependency:tree
```

| Command | What it does |
|---|---|
| `mvn compile` | Runs the lifecycle through `compile`, producing compiled classes. |
| `mvn test` | Runs the lifecycle through `test`, including unit tests. |
| `mvn package` | Packages the compiled code and resources into a distributable artifact such as a JAR. |
| `mvn clean` | Deletes previously generated build output. |
| `mvn install` | Installs the package into the local Maven repository for use by other local projects. |
| `mvn clean install` | Cleans, builds, tests, packages, and installs the project. |
| `mvn dependency:tree` | Displays the dependency graph, including transitive dependencies. |

The important lifecycle distinction is that a phase request runs all preceding phases. For example, `mvn package` runs the phases through `package`; it is not just an isolated packaging goal. `install` additionally makes the artifact available in the local repository, while `deploy` is intended for a remote release repository.

## 4. Dependencies and repositories

Maven has three relevant repository levels:

1. **Local repository**: downloaded dependencies and locally built artifacts on the developer's machine.
2. **Central repository**: the public Maven Central repository.
3. **Remote repository**: an organization-specific repository or artifact host.

Declare dependencies in `pom.xml`; Maven resolves them and their transitive dependencies. Use `mvn dependency:tree` when diagnosing version conflicts or unexpected transitive libraries. Dependency scopes such as `test` and `provided` control when a library is required.

## 5. Practical check

For a small project, verify the build in this order:

```bash
mvn clean install
mvn dependency:tree
```

Inspect `target/` for the packaged artifact and confirm that tests ran during `install`. If a dependency is missing or a version conflict appears, use the dependency tree rather than manually downloading JARs.

## References

- [DEV.to article: Maven In Java](https://dev.to/abimanyu_p_9e75124634d2a4/maven-in-java-4c0p)
- [Apache Maven: Introduction to the POM](https://maven.apache.org/guides/introduction/introduction-to-the-pom.html)
- [Apache Maven: Maven in 5 Minutes](https://maven.apache.org/guides/getting-started/maven-in-five-minutes.html)

Research cross-checked the article against the official Maven POM and lifecycle documentation. The commands were not executed in this run.
