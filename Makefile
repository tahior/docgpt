include .env
export

IMAGE_NAME=docgpt
image: ## Build the container image
	docker build -t $(IMAGE_NAME) \
	--build-arg OPENAI_API_KEY=${OPENAI_API_KEY} \
	--build-arg HOST=${HOST} \
	--build-arg PORT=${PORT} .

run: ## Run the container
	docker run -d -p 127.0.0.1:1337:1337 --rm -it ${IMAGE_NAME}:latest

help: ## Display this help screen
	@grep -h -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'
