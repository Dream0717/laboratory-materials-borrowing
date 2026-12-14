<template>
  <q-page class="about-page">
    <div class="about-inner">
      <div class="about-hero">
        <div class="text-h5 text-weight-medium">{{ $t('about.title') }}</div>
        <div class="text-subtitle1 q-mt-xs">{{ $t('index.webtitle') }}</div>
        <div class="text-caption text-grey-7 q-mt-sm">{{ $t('about.github_desc') }}</div>
        <div class="q-mt-md row q-gutter-sm items-center">
          <q-badge color="primary" class="q-px-sm q-py-xs">V1.0</q-badge>
          <span class="text-body2 text-grey-8">{{ $t('about.vendor_line') }}</span>
        </div>
      </div>

      <div class="about-section">
        <div class="text-subtitle1 text-weight-medium q-mb-sm">{{ $t('about.intro_title') }}</div>
        <p class="about-text">{{ $t('about.intro') }}</p>
      </div>

      <div class="about-section">
        <div class="text-subtitle1 text-weight-medium q-mb-sm">{{ $t('about.github_title') }}</div>
        <p class="about-text">{{ $t('about.github_body') }}</p>
      </div>

      <div class="about-section">
        <div class="text-subtitle1 text-weight-medium q-mb-sm">{{ $t('about.features_title') }}</div>
        <div class="row q-col-gutter-md">
          <div class="col-12 col-sm-6" v-for="(item, idx) in featureItems" :key="idx">
            <div class="feature-block">
              <div class="text-body2 text-weight-medium">{{ item.title }}</div>
              <div class="text-caption text-grey-8 q-mt-xs">{{ item.desc }}</div>
            </div>
          </div>
        </div>
      </div>

      <div class="about-section">
        <div class="text-subtitle1 text-weight-medium q-mb-sm">{{ $t('about.stack_title') }}</div>
        <p class="about-text">{{ $t('about.stack_body') }}</p>
      </div>

      <div class="about-footer text-caption text-grey-7">
        {{ $t('about.footer') }}
      </div>
    </div>
  </q-page>
</template>

<script>
export default {
  name: 'AboutPage',
  computed: {
    featureItems () {
      return [
        { title: this.$t('about.feature_1'), desc: this.$t('about.feature_1_desc') },
        { title: this.$t('about.feature_2'), desc: this.$t('about.feature_2_desc') },
        { title: this.$t('about.feature_3'), desc: this.$t('about.feature_3_desc') },
        { title: this.$t('about.feature_4'), desc: this.$t('about.feature_4_desc') },
        { title: this.$t('about.feature_5'), desc: this.$t('about.feature_5_desc') },
        { title: this.$t('about.feature_6'), desc: this.$t('about.feature_6_desc') }
      ]
    }
  }
}
</script>

<style scoped>
.about-page {
  min-height: 100%;
  background: linear-gradient(180deg, #f4f7fb 0%, #eef2f7 45%, #e8edf4 100%);
}
.about-inner {
  min-height: 100%;
  padding: 28px 32px 40px;
  box-sizing: border-box;
}
.about-hero {
  padding-bottom: 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
  margin-bottom: 20px;
}
.about-section {
  margin-bottom: 24px;
}
.about-text {
  margin: 0;
  line-height: 1.75;
  color: #334155;
  white-space: pre-line;
}
.feature-block {
  height: 100%;
  padding: 14px 16px;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid rgba(15, 23, 42, 0.08);
}
.about-footer {
  padding-top: 8px;
  border-top: 1px solid rgba(0, 0, 0, 0.06);
}
@media (max-width: 600px) {
  .about-inner {
    padding: 16px;
  }
}
</style>
