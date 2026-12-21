{{- define "promptlens.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "promptlens.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "promptlens.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
