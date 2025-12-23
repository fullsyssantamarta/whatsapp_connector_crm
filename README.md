# WhatsApp Connector CRM - Funcionalidades Extendidas

## 📋 Descripción

Este módulo extiende la integración entre WhatsApp Connector y CRM de Odoo, permitiendo:

- ✅ Enviar cotizaciones en PDF por WhatsApp
- ✅ Notificaciones automáticas de cambios de etapa del CRM
- ✅ Comunicación bidireccional con clientes desde el CRM

## 🚀 Funcionalidades Principales

### 1. Envío de Cotizaciones por WhatsApp

**Botón:** "Enviar Cotización WhatsApp" (visible solo si hay conversación asociada)

**¿Cómo funciona?**
- Se busca la orden de venta/cotización relacionada con el lead
- Se genera automáticamente el PDF de la cotización
- Se envía un mensaje personalizado con:
  - Nombre del cliente
  - Número de cotización
  - Monto total y moneda
- Se adjunta el PDF de la cotización
- Se registra la acción en el chatter del lead

**Requisitos:**
- El lead debe tener una conversación de WhatsApp asociada (`conversation_id`)
- Debe existir una cotización (sale.order) vinculada al lead

### 2. Notificaciones Automáticas de Cambio de Etapa

**Campo:** "Notificar Cambios de Etapa por WhatsApp" (checkbox)

**¿Cómo funciona?**
- Cuando cambia la etapa de un lead y el checkbox está activo
- Se envía automáticamente un mensaje al cliente por WhatsApp
- Mensajes personalizados según el tipo de cambio:

**Etapa Ganada (Won):**
```
🎉 ¡Excelente noticia!

Tu oportunidad *[Nombre]* ha sido marcada como *Ganada*.

Pronto nos pondremos en contacto para los siguientes pasos.

¡Gracias por confiar en nosotros!
```

**Etapa Perdida (Lost):**
```
Hola [Cliente],

Te informamos que la oportunidad *[Nombre]* no prosperó en esta ocasión.

Sin embargo, seguimos a tu disposición para futuras oportunidades.

¡Gracias!
```

**Otros cambios de etapa:**
```
Hola [Cliente],

Tu oportunidad *[Nombre]* ha cambiado de etapa:

*Etapa anterior:* [Etapa anterior]
*Nueva etapa:* [Nueva etapa]

Estamos trabajando en tu solicitud.
```

## 📦 Instalación

1. Asegúrate de tener instalados los módulos dependientes:
   - `whatsapp_connector`
   - `crm`
   - `sale`
   - `sale_crm`

2. Copia el módulo en la carpeta de addons

3. Actualiza la lista de aplicaciones:
```bash
odoo-bin -u whatsapp_connector_crm -d tu_base_de_datos
```

## 🔧 Configuración

### Para usar las funcionalidades:

1. **Asociar conversación al lead:**
   - Crea o edita un lead en el CRM
   - Asegúrate de que el campo `ChatRoom` tenga una conversación asociada

2. **Activar notificaciones:**
   - Marca el checkbox "Notificar Cambios de Etapa por WhatsApp"
   - Esto enviará mensajes automáticos cuando cambies la etapa

3. **Enviar cotización:**
   - Crea una cotización vinculada al lead
   - Presiona el botón "Enviar Cotización WhatsApp"

## 🔒 Seguridad

- Solo los usuarios con permisos de CRM pueden enviar cotizaciones
- Los errores de envío se registran en el log del sistema
- Las notificaciones se registran en el chatter del lead para auditoría

## 🐛 Solución de Problemas

### Error: "Este lead no tiene una conversación de WhatsApp asociada"
**Solución:** Asigna una conversación de WhatsApp al lead desde el campo `ChatRoom`

### Error: "No se encontró una cotización para este lead"
**Solución:** Crea una cotización (orden de venta) y vincúlala al lead

### Las notificaciones no se envían automáticamente
**Solución:** Verifica que:
- El checkbox "Notificar Cambios de Etapa por WhatsApp" esté marcado
- El lead tenga una conversación asociada
- El módulo `whatsapp_connector` esté correctamente configurado

## 📝 Logs

Los errores y eventos importantes se registran con el prefijo:
```
[whatsapp_connector_crm]
```

Para ver los logs:
```bash
tail -f /var/log/odoo/odoo-server.log | grep whatsapp_connector_crm
```

## 🤝 Soporte

Para reportar problemas o sugerencias, contacta al equipo de desarrollo.

## 📄 Licencia

OPL-1 (Odoo Proprietary License v1.0)

---

**Versión:** 18.0.5.0  
**Autor:** AcruxLab  
**Fecha de actualización:** Diciembre 2024
