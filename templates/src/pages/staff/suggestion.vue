<template>
  <div>
    <transition appear enter-active-class="animated fadeIn">
      <q-table
        class="my-sticky-header-column-table shadow-24 align-fix-table"
        :data="rows"
        row-key="id"
        :loading="loading"
        :columns="columns"
        flat
        bordered
        hide-bottom
        :pagination="{ rowsPerPage: 0 }"
        :table-style="{ height: height }"
      >
        <template v-slot:top>
          <q-btn color="primary" icon="add" :label="$t('labborrow.suggestion_submit')" @click="dlg = true" />
          <q-space />
          <q-btn :label="$t('refresh')" icon="refresh" @click="load" />
        </template>
        <template v-slot:body-cell-attachment="props">
          <q-td :props="props"><a v-if="props.row.attachment" href="#" @click.prevent="preview(props.row)">{{ props.row.attachment_name || '预览附件' }}</a><span v-else>-</span></q-td>
        </template>
      </q-table>
    </transition>
    <attachment-preview v-model="previewOpen" :url="previewUrl" :file-name="previewName" />

    <q-dialog v-model="dlg" persistent>
      <q-card style="min-width: 420px">
        <q-card-section class="text-h6">{{ $t('labborrow.suggestion_submit') }}</q-card-section>
        <q-card-section>
          <q-input
            dense
            outlined
            type="textarea"
            autogrow
            v-model="content"
            :label="$t('labborrow.suggestion_content')"
          />
          <q-file dense outlined v-model="attachment" label="附件（可选）" accept=".pdf,.doc,.docx,.xls,.xlsx,.png,.jpg,.jpeg,.txt,.zip" max-file-size="10485760" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="$t('cancel')" v-close-popup />
          <q-btn color="primary" :label="$t('submit')" :loading="submitting" @click="submit" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </div>
</template>

<script>
import { getauth, postauth, baseurl } from 'boot/axios_request'
import { Notify } from 'quasar'
import AttachmentPreview from 'components/AttachmentPreview.vue'

export default {
  name: 'PageSuggestion',
  components: { AttachmentPreview },
  data () {
    return {
      loading: false,
      submitting: false,
      dlg: false,
      content: '',
      attachment: null,
      previewOpen: false,
      previewUrl: '',
      previewName: '',
      height: this.$q.screen.height - 220 + 'px',
      rows: [],
      columns: [
        { name: 'content', label: this.$t('labborrow.suggestion_content'), field: 'content', align: 'left' },
        { name: 'attachment', label: '附件', field: 'attachment_name', align: 'center' },
        { name: 'status_label', label: this.$t('labborrow.status'), field: 'status_label', align: 'center' },
        { name: 'create_time', label: this.$t('createtime'), field: 'create_time', align: 'center' },
        { name: 'handled_by', label: this.$t('labborrow.todo_handler'), field: 'handled_by', align: 'center' },
        { name: 'handled_time', label: this.$t('labborrow.todo_handled_time'), field: 'handled_time', align: 'center' }
      ]
    }
  },
  methods: {
    preview (row) {
      this.previewUrl = /^https?:/i.test(row.attachment) ? row.attachment : baseurl.replace(/\/$/, '') + (row.attachment.startsWith('/') ? row.attachment : '/' + row.attachment)
      this.previewName = row.attachment_name || row.attachment
      this.previewOpen = true
    },
    load () {
      this.loading = true
      getauth('labborrow/suggestion/').then(res => {
        this.rows = res.results || []
        this.loading = false
      }).catch(() => {
        this.rows = []
        this.loading = false
      })
    },
    submit () {
      const content = (this.content || '').trim()
      if (!content) {
        Notify.create({ message: this.$t('labborrow.suggestion_required'), color: 'warning' })
        return
      }
      this.submitting = true
      const form = new FormData()
      form.append('content', content)
      if (this.attachment) form.append('attachment', this.attachment)
      postauth('labborrow/suggestion/', form).then(res => {
        Notify.create({ message: res.detail || '已提交', color: 'positive', icon: 'check' })
        this.content = ''
        this.attachment = null
        this.dlg = false
        this.load()
      }).catch(err => {
        Notify.create({
          message: (err && (err.detail || err.message)) || this.$t('labborrow.suggestion_failed'),
          color: 'negative',
          icon: 'close'
        })
      }).finally(() => {
        this.submitting = false
      })
    }
  },
  mounted () {
    this.load()
  }
}
</script>

