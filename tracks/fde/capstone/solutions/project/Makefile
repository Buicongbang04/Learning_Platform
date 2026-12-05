SHELL := /bin/sh

SITE ?= lawfirm-staging
BUNDLE_DIR ?= dist/bundle-$(SITE)
SSH ?=
-include sites/$(SITE).conf
SUDO ?= $(if $(filter podman k3s,$(QUILLO_RUNTIME)),,sudo)
REMOTE_BUNDLE ?= $(if $(SSH),bundle,$(BUNDLE_DIR))
PYTHON ?= python3
QUILLO_RELEASE_DIR ?=
QUILLO_RELEASE_SHA256 ?=
COMPOSE_BIN ?=
SIZING ?= reports/sizing.md
SIZE_SITE ?= lab-open
GPU ?= 0
MODEL ?=
SIZE_PREFIX ?= quillo-size
REGISTRY ?= $(QUILLO_REGISTRY)
SECRETS_DIR ?=
K8S_NAMESPACE ?= $(or $(QUILLO_NAMESPACE),quillo)
K8S_RELEASE ?= $(or $(QUILLO_RELEASE),quillo)
OUT ?=
export QUILLO_RELEASE_DIR QUILLO_RELEASE_SHA256 COMPOSE_BIN REGISTRY

.PHONY: help survey bundle install verify size deploy connector-once support-bundle test

help:
	@echo "make survey  [SSH='ssh fde@may-khach'] [SITE=...]   khảo sát máy khách, preflight so với REQUIREMENTS"
	@echo "make bundle  SITE=... QUILLO_RELEASE_DIR=...         dựng bundle offline vào BUNDLE_DIR"
	@echo "make install [SSH=...] [REMOTE_BUNDLE=...]           cài từ bundle đã chép sang máy khách"
	@echo "make verify  [SSH=...] [REMOTE_BUNDLE=...]           kiểm quillo đang chạy đúng"
	@echo "make size    SSH=... [REMOTE_BUNDLE=...] [GPU=1 MODEL=<gguf>] đo llama.cpp trên máy đích, ghi reports/sizing.md"
	@echo "make deploy  SITE=lawfirm-prod SSH=... [REGISTRY=...] [SECRETS_DIR=<ngoài repo>] Helm vào namespace k3s"
	@echo "make connector-once SITE=lawfirm-prod SSH=...         chạy connector file share một lần (Job từ CronJob)"
	@echo "make support-bundle SITE=lawfirm-prod SSH=... OUT=<tệp .tar.gz>  thu support bundle (chỉ đọc, đã che secret)"
	@echo "make test                                            test của chính repo này"

survey:
	$(SSH) sh -s < survey/site_survey.sh > reports/survey-$(SITE).json.tmp
	mv reports/survey-$(SITE).json.tmp reports/survey-$(SITE).json
	$(PYTHON) survey/preflight.py reports/survey-$(SITE).json survey/REQUIREMENTS.yaml > reports/preflight-$(SITE).json; \
	rc=$$?; cat reports/preflight-$(SITE).json; exit $$rc

bundle:
	sh delivery/build_bundle.sh "$(SITE)" "$(BUNDLE_DIR)"

install:
	$(SSH) $(SUDO) bash $(REMOTE_BUNDLE)/install.sh

verify:
	$(SSH) sh $(REMOTE_BUNDLE)/verify.sh

size:
	$(SSH) sh -s -- bundle=$(REMOTE_BUNDLE) site=$(SIZE_SITE) gpu=$(GPU) model=$(MODEL) prefix=$(SIZE_PREFIX) \
		< sizing/benchmark.sh > $(SIZING).front || { rm -f $(SIZING).front; exit 1; }
	sh sizing/render.sh $(SIZING).front $(SIZING) reports/sizing.md; rc=$$?; rm -f $(SIZING).front; exit $$rc

deploy:
	@printf '%s\n' "$$REGISTRY" | grep -Eqx '[A-Za-z0-9.-]+(:[0-9]{1,5})?' \
		|| { echo "REGISTRY phải có dạng host[:cổng], nhận: $$REGISTRY" >&2; exit 2; }
ifeq ($(strip $(SECRETS_DIR)),)
	$(SSH) bash $(REMOTE_BUNDLE)/install.sh --registry $(REGISTRY) < /dev/null
else
	sh delivery/k3s/secrets_tar.sh "$(SECRETS_DIR)" | $(SSH) bash $(REMOTE_BUNDLE)/install.sh --registry $(REGISTRY) --secrets-stdin
endif

connector-once:
	$(SSH) sh -s -- $(K8S_NAMESPACE) < connector/run_once.sh

support-bundle:
	@case "$(OUT)" in *.tar.gz) ;; *) echo "OUT phải là đường dẫn tệp .tar.gz, nhận: '$(OUT)'" >&2; exit 2 ;; esac
	$(SSH) sh -s -- $(K8S_NAMESPACE) $(K8S_RELEASE) < support/support_bundle.sh > "$(OUT).part" \
		|| { rm -f "$(OUT).part"; echo "support-bundle: thu thập lỗi trên máy khách" >&2; exit 1; }
	gzip -t "$(OUT).part" || { rm -f "$(OUT).part"; echo "support-bundle: tệp nhận về không phải gzip" >&2; exit 1; }
	mv "$(OUT).part" "$(OUT)"
	@echo "support bundle: $(OUT)"

test:
	$(PYTHON) -m pytest -q tests
