FROM node:20-alpine

WORKDIR /app
COPY dashboard/package.json /app/package.json
COPY dashboard/src /app/src
EXPOSE 5173
CMD ["npm", "run", "dev"]
