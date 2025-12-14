# Use a specific version of Nginx for reproducibility
FROM nginx:1.25-alpine

# Copy the built static files from the frontend-react service's build context.
# The 'frontend-react' name here refers to the service name in docker-compose.yaml.
COPY --from=invoice-frontend-builder /app/build /usr/share/nginx/html

# Copy the Nginx configuration file
COPY ./nginx/nginx.conf /etc/nginx/conf.d/default.conf

# Expose port 80 for incoming HTTP traffic
EXPOSE 80

# Start Nginx in the foreground
CMD ["nginx", "-g", "daemon off;"]
