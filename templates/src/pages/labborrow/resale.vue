<template>
  <div>
    <q-table class="align-fix-table" :data="rows" :columns="columns" row-key="id" flat bordered :loading="loading" hide-bottom>
      <template v-slot:top>
        <q-btn icon="refresh" :label="$t('refresh')" @click="load" />
        <q-space />
      </template>
      <template v-slot:body-cell-attachments="props">
        <q-td :props="props"><q-btn v-for="(url, i) in props.row.attachments" :key="url" dense flat color="primary" :label="`${$t('labborrow.attachment')} ${i + 1}`" @click="preview(url, props.row.attachment_names && props.row.attachment_names[i])" /></q-td>
      </template>
      <template v-slot:body-cell-action="props">
        <q-td :props="props">
            <q-btn v-if="isManager && props.row.status === 'pending'" dense color="positive" :label="$t('labborrow.resale_approve')" @click="review(props.row, 'approve')" />
          <q-btn v-if="isManager && props.row.status === 'pending'" dense color="negative" :label="$t('labborrow.resale_reject')" @click="review(props.row, 'reject')" />
        </q-td>
      </template>
    </q-table>
    <q-dialog v-model="formDlg"><q-card style="min-width: 440px"><q-card-section class="text-h6">{{ $t('labborrow.resale_submit') }}</q-card-section><q-card-section>
      <q-select v-model="form.borrow_id" :options="borrowOptions" option-value="id" option-label="label" emit-value map-options clearable :label="$t('labborrow.resale_borrow')" @input="setBorrowMaterial" />
      <q-select v-if="!form.borrow_id" v-model="form.material_id" :options="materialOptions" option-value="id" option-label="label" emit-value map-options :label="$t('labborrow.resale_material')" />
      <q-input v-model="form.reason" :label="$t('labborrow.resale_reason')" type="textarea" />
      <q-file v-model="files" multiple use-chips :label="$t('labborrow.resale_attachment')" accept=".pdf,.png,.jpg,.jpeg,.webp,.xls,.xlsx,.txt,.doc,.docx" />
    </q-card-section><q-card-actions align="right"><q-btn flat :label="$t('cancel')" v-close-popup /><q-btn color="primary" :label="$t('submit')" @click="submit" /></q-card-actions></q-card></q-dialog>
    <attachment-preview v-model="viewerDlg" :url="viewerUrl" :file-name="viewerName" />
    <q-btn fab color="deep-orange" icon="add" class="fixed-bottom-right q-ma-lg" @click="formDlg = true" />
  </div>
</template>

<script>
import { getauth, postauth, baseurl } from 'boot/axios_request'
import { LocalStorage, Notify } from 'quasar'
import AttachmentPreview from 'components/AttachmentPreview.vue'
export default {
  name: 'LabResale',
  components: { AttachmentPreview },
  data () {
    return {
      rows: [],
      loading: false,
      borrowOptions: [],
      materialOptions: [],
      loadingChoices: false,
      formDlg: false,
      viewerDlg: false,
      viewerUrl: '',
      viewerName: '',
      files: [],
      form: { material_id: '', borrow_id: '', reason: '' },
      columns: [
        { name: 'material_id', label: this.$t('labborrow.material_id'), field: 'material_id', align: 'left' },
        { name: 'status', label: this.$t('labborrow.status'), field: 'status_label', align: 'center' },
        { name: 'reason', label: this.$t('labborrow.reason'), field: 'reason', align: 'left' },
        { name: 'attachments', label: this.$t('attachment'), field: 'attachments', align: 'center' },
        { name: 'action', label: this.$t('action'), field: 'action', align: 'center' }
      ]
    }
  },
  computed: { isManager () { return ['Master', 'Admin', '总管', '管理员', 'system'].includes(LocalStorage.getItem('staff_type')) } },
  methods: {
    load () {
      this.loading = true
      getauth('labborrow/resale/').then(res => {
        this.rows = (res.results || []).map(row => ({
          ...row,
          status_label: this.$t('labborrow.resale_status_' + (row.status || 'pending'))
        }))
      }).finally(() => { this.loading = false })
      this.loadingChoices = true
      Promise.all([getauth('labborrow/material/?status=in_stock&max_page=500'), getauth('labborrow/borrow/?status=borrowed&mine=1&max_page=500')]).then(([materials, borrows]) => {
        this.materialOptions = (materials.results || materials || []).map(item => ({ ...item, label: `${item.product_name} / ${item.serial_no}` }))
        this.borrowOptions = (borrows.results || borrows || []).map(item => ({ ...item, label: `${item.product_name} / ${item.serial_no} (${this.$t('labborrow.due_return_date')} ${item.due_date})` }))
      }).finally(() => { this.loadingChoices = false })
    },
    setBorrowMaterial (borrowId) {
      const borrow = this.borrowOptions.find(item => item.id === borrowId)
      this.form.material_id = borrow ? borrow.material_id : ''
    },
    submit () {
      const fd = new FormData()
      if (this.form.material_id) fd.append('material_id', this.form.material_id)
      if (this.form.borrow_id) fd.append('borrow_id', this.form.borrow_id)
      fd.append('reason', this.form.reason)
      this.files.forEach(f => fd.append('attachments', f))
      postauth('labborrow/resale/', fd).then(res => { Notify.create({ message: res.detail, color: 'positive' }); this.formDlg = false; this.load() })
    },
    review (row, action) { postauth('labborrow/resale/' + row.id + '/action/', { action }).then(() => { Notify.create({ message: this.$t('labborrow.resale_processed'), color: 'positive' }); this.load() }) },
    preview (url, name) { this.viewerUrl = /^https?:/.test(url) ? url : baseurl + url; this.viewerName = name || url; this.viewerDlg = true }
  },
  mounted () { this.load() }
}
</script>

