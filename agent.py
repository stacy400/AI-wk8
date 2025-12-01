{
  "name": "AutoParts AI Agent Simulation",
  "nodes": [
    {
      "parameters": {
        "path": "autoparts/webhook",
        "httpMethod": "POST",
        "options": {}
      },
      "name": "Production Webhook",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 1,
      "position": [150, 250]
    },
    {
      "parameters": {
        "requestMethod": "POST",
        "url": "={{$env.VISION_SERVICE_URL}}",
        "jsonParameters": true,
        "options": {},
        "bodyParametersJson": "={ \"image_url\": $json[\"image_url\"], \"meta\": { \"machine_id\": $json.machine_id } }"
      },
      "name": "Vision Model (HTTP Request)",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 1,
      "position": [450, 150]
    },
    {
      "parameters": {
        "functionCode": "items[0].json.defect_prob = $json[\"defect_prob\"] || (items[0].json.result && items[0].json.result.probability) || 0;\nreturn items;"
      },
      "name": "Normalize Vision Output",
      "type": "n8n-nodes-base.function",
      "typeVersion": 1,
      "position": [700, 150]
    },
    {
      "parameters": {
        "conditions": {
          "boolean": [],
          "number": [
            {
              "value1": "={{$json[\"defect_prob\"]}}",
              "operation": "larger",
              "value2": 0.65
            }
          ],
          "string": []
        }
      },
      "name": "Defect? (IF)",
      "type": "n8n-nodes-base.if",
      "typeVersion": 1,
      "position": [950, 150]
    },
    {
      "parameters": {
        "requestMethod": "POST",
        "url": "={{$env.PM_SERVICE_URL}}/predict",
        "jsonParameters": true,
        "bodyParametersJson": "={ \"machine_id\": $json.machine_id, \"vibration\": $json.vibration, \"temperature\": $json.temperature }"
      },
      "name": "Predictive Maintenance (HTTP Request)",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 1,
      "position": [700, 350]
    },
    {
      "parameters": {
        "requestMethod": "POST",
        "url": "={{$env.ERP_API_URL}}/tickets",
        "jsonParameters": true,
        "bodyParametersJson": "={ \"machine_id\": $json.machine_id, \"issue\": $json.issue || \"defect detected\", \"eta_hours\": $json.predicted_failure_hours || null }"
      },
      "name": "Create ERP Ticket",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 1,
      "position": [1250, 150]
    },
    {
      "parameters": {
        "functionCode": "return [{ json: { text: `Operator alert: Machine ${$json.machine_id} - defect_prob=${$json.defect_prob || 0}. Action: inspect and remove part.` } }];"
      },
      "name": "Prepare Operator Message",
      "type": "n8n-nodes-base.function",
      "typeVersion": 1,
      "position": [1250, 300]
    },
    {
      "parameters": {
        "channel": "={{$env.OPERATOR_CHAT_CHANNEL}}",
        "text": "={{$json.text}}"
      },
      "name": "Send Operator Message (Webhook/Chat)",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 1,
      "position": [1500, 300]
    },
    {
      "parameters": {
        "operation": "insert",
        "table": "inspection_logs",
        "columns": "machine_id, timestamp, defect_prob, vibration, temperature, notes",
        "columnsValues": "={{[$json.machine_id, $now.toISOString(), $json.defect_prob || null, $json.vibration || null, $json.temperature || null, $json.issue || null]}}"
      },
      "name": "Insert DB Log (Postgres)",
      "type": "n8n-nodes-base.postgres",
      "typeVersion": 1,
      "position": [1500, 150]
    },
    {
      "parameters": {
        "requestMethod": "POST",
        "url": "={{$env.DASHBOARD_API_URL}}/ingest",
        "jsonParameters": true,
        "bodyParametersJson": "={ \"machine_id\": $json.machine_id, \"defect_prob\": $json.defect_prob, \"predicted_failure_hours\": $json.predicted_failure_hours || null, \"ts\": $now.toISOString() }"
      },
      "name": "Dashboard Update (HTTP Request)",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 1,
      "position": [1500, 450]
    }
  ],
  "connections": {
    "Production Webhook": {
      "main": [
        [
          {
            "node": "Vision Model (HTTP Request)",
            "type": "main",
            "index": 0
          },
          {
            "node": "Predictive Maintenance (HTTP Request)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Vision Model (HTTP Request)": {
      "main": [
        [
          {
            "node": "Normalize Vision Output",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Normalize Vision Output": {
      "main": [
        [
          {
            "node": "Defect? (IF)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Defect? (IF)": {
      "main": [
        [
          {
            "node": "Create ERP Ticket",
            "type": "main",
            "index": 0
          },
          {
            "node": "Insert DB Log (Postgres)",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Prepare Operator Message",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Create ERP Ticket": {
      "main": [
        [
          {
            "node": "Send Operator Message (Webhook/Chat)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Predictive Maintenance (HTTP Request)": {
      "main": [
        [
          {
            "node": "Dashboard Update (HTTP Request)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Prepare Operator Message": {
      "main": [
        [
          {
            "node": "Send Operator Message (Webhook/Chat)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  },
  "active": false,
  "settings": {}
}
