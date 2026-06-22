# Use an official OpenJDK runtime as the base image
FROM eclipse-temurin:17-jdk-jammy

# Set the working directory inside the container
WORKDIR /app

# Copy the Maven project files
COPY mvnw .
COPY .mvn .mvn
COPY pom.xml .
COPY src ./src
# Copy the application JAR file (if already built)
# Uncomment the following line if you're copying a pre-built JAR:
# COPY target/your-application.jar app.jar

# Set execute permissions for mvnw
RUN chmod +x ./mvnw

# Build the application using Maven
RUN ./mvnw clean package -DskipTests

# Expose the port your application will run on
EXPOSE 8080

# Run the application
ENTRYPOINT ["java", "-jar", "target/cssystem-0.0.1-SNAPSHOT.jar"]