{{/*
Expand the name of the chart.
*/}}
{{- define "todoai-backend.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
We truncate at 63 chars because some Kubernetes name fields are limited to this (by the DNS naming spec).
If release name contains chart name it will be used as a full name.
*/}}
{{- define "todoai-backend.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "todoai-backend.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "todoai-backend.labels" -}}
helm.sh/chart: {{ include "todoai-backend.chart" . }}
{{ include "todoai-backend.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "todoai-backend.selectorLabels" -}}
app.kubernetes.io/name: {{ include "todoai-backend.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app: backend
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "todoai-backend.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "todoai-backend.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}

{{/*
Create the name of the configmap
*/}}
{{- define "todoai-backend.configmapName" -}}
{{- printf "%s-config" (include "todoai-backend.fullname" .) }}
{{- end }}

{{/*
Create the name of the service
*/}}
{{- define "todoai-backend.serviceName" -}}
{{- printf "%s-svc" (include "todoai-backend.fullname" .) }}
{{- end }}
