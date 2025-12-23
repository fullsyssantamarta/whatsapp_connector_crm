# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError
import base64
import logging

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = 'crm.lead'

    conversation_id = fields.Many2one('acrux.chat.conversation', 'ChatRoom',
                                      ondelete='set null', copy=False)
    notify_stage_change = fields.Boolean('Notificar Cambios de Etapa por WhatsApp', default=True,
                                         help="Enviar notificación al cliente cuando cambie la etapa del lead")

    def action_send_quotation_whatsapp(self):
        """Enviar cotización por WhatsApp"""
        self.ensure_one()
        
        if not self.conversation_id:
            raise UserError(_('Este lead no tiene una conversación de WhatsApp asociada.'))
        
        # Buscar la orden de venta relacionada
        sale_order = self.env['sale.order'].search([('opportunity_id', '=', self.id)], limit=1)
        
        if not sale_order:
            raise UserError(_('No se encontró una cotización para este lead.'))
        
        # Generar el PDF de la cotización
        pdf_content, pdf_type = self.env['ir.actions.report']._render_qweb_pdf(
            'sale.action_report_saleorder', sale_order.ids
        )
        
        # Crear el archivo adjunto
        attachment = self.env['ir.attachment'].create({
            'name': f'Cotizacion_{sale_order.name}.pdf',
            'type': 'binary',
            'datas': base64.b64encode(pdf_content),
            'mimetype': 'application/pdf',
            'res_model': 'crm.lead',
            'res_id': self.id,
        })
        
        # Mensaje de texto que acompaña la cotización
        message = f"""Estimado(a) {self.partner_id.name or 'Cliente'},

Reciba un cordial saludo.

Adjunto encontrará la cotización solicitada con la siguiente información:

*N° de Cotización:* {sale_order.name}
*Monto Total:* ${sale_order.amount_total:,.2f} {sale_order.currency_id.name}
*Validez:* {sale_order.validity_date.strftime('%d/%m/%Y') if sale_order.validity_date else 'Por definir'}

Quedamos a su disposición para cualquier aclaración o información adicional que requiera.

Atentamente,
{self.env.company.name}"""
        
        # Enviar mensaje de texto
        self.conversation_id.send_message(message)
        
        # Enviar el PDF como archivo adjunto
        msg_data = {
            'ttype': 'file',
            'res_model': 'ir.attachment',
            'res_id': attachment.id,
        }
        self.conversation_id.send_message(msg_data)
        
        # Registrar en el chatter
        self.message_post(
            body=_('Cotización enviada por WhatsApp.'),
            attachment_ids=[attachment.id]
        )
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Éxito'),
                'message': _('Cotización enviada correctamente por WhatsApp.'),
                'type': 'success',
                'sticky': False,
            }
        }

    def write(self, vals):
        """Sobrescribir write para detectar cambios de etapa y notificar"""
        # Detectar si hay cambio de etapa
        if 'stage_id' in vals and self.notify_stage_change:
            old_stage = self.stage_id
            res = super(SaleOrder, self).write(vals)
            
            for lead in self:
                if lead.conversation_id and old_stage != lead.stage_id:
                    lead._notify_stage_change_whatsapp(old_stage, lead.stage_id)
            
            return res
        
        return super(SaleOrder, self).write(vals)

    def _notify_stage_change_whatsapp(self, old_stage, new_stage):
        """Enviar notificación de cambio de etapa por WhatsApp"""
        self.ensure_one()
        
        if not self.conversation_id:
            return
        
        # Personalizar mensajes según la etapa
        stage_messages = {
            'won': f"""Estimado(a) {self.partner_id.name or 'Cliente'},

Nos complace informarle que su solicitud *{self.name}* ha sido aprobada exitosamente.

En breve, nuestro equipo se pondrá en contacto con usted para coordinar los siguientes pasos del proceso.

Agradecemos la confianza depositada en {self.env.company.name}.

Atentamente,
{self.user_id.name if self.user_id else 'Equipo Comercial'}""",
            
            'lost': f"""Estimado(a) {self.partner_id.name or 'Cliente'},

Le informamos que después de una cuidadosa evaluación, la oportunidad *{self.name}* no ha podido prosperar en esta ocasión.

No obstante, valoramos su interés y permanecemos a su disposición para futuras oportunidades de negocio.

Atentamente,
{self.env.company.name}"""
        }
        
        # Mensaje genérico para otros cambios de etapa
        if new_stage.is_won:
            message = stage_messages.get('won')
        elif not new_stage.is_won and old_stage.is_won:
            message = stage_messages.get('lost')
        else:
            message = f"""Estimado(a) {self.partner_id.name or 'Cliente'},

Le informamos que el estado de su solicitud *{self.name}* ha sido actualizado:

*Etapa anterior:* {old_stage.name}
*Nueva etapa:* {new_stage.name}

Estamos trabajando en tu solicitud."""
        
        try:
            self.conversation_id.send_message(message)
            
            # Registrar en el chatter
            self.message_post(
                body=_('Notificación de cambio de etapa enviada por WhatsApp: %s → %s') % (old_stage.name, new_stage.name)
            )
            
            _logger.info(f'Notificación de cambio de etapa enviada por WhatsApp para lead {self.id}')
            
        except Exception as e:
            _logger.error(f'Error al enviar notificación de cambio de etapa por WhatsApp: {str(e)}')

    def action_toggle_whatsapp_notifications(self):
        """Activar/Desactivar notificaciones de WhatsApp"""
        for lead in self:
            lead.notify_stage_change = not lead.notify_stage_change
        
        return True
