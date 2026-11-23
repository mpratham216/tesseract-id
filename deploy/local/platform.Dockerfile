FROM eclipse-temurin:25-jdk@sha256:ce2ef9d2d67a68de5e196d4de9d743327c44a10b57fe02ec39f572c652cacfd3 AS build
WORKDIR /src
COPY . .
RUN sh gradlew bootJar -x test --no-daemon

FROM eclipse-temurin:25-jre@sha256:4ed132f6832e9804b123e89a849a7b4502756ae64a4ee08ebab939d9d5d0a9fa
COPY --from=build /src/build/libs/*-SNAPSHOT.jar /app.jar
USER 1000
ENTRYPOINT ["java", "-jar", "/app.jar"]
