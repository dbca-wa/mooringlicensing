<template>
    <div id="bypassPayment">
        <modal v-model:show="isModalOpen"transition="modal fade" @ok="ok()" @cancel="cancel()" :processing="submitting" :title="title" large>
            <div class="container-fluid">
                <div class="row">
                    <form   name="bypassForm">
                        <alert v-model:show="showError" type="danger"><strong>{{errorString}}</strong></alert>
                        <alert type="warning">
                            <strong>Caution</strong> 
                            This form will cancel the application invoice and forward the application to the approval/printing sticker stage.
                            This cannot be reversed through ordinary means.
                            </br></br>
                            Please consider whether or not the payment amount should be recorded as paid. If <strong>this</strong> application has already been paid for, for example, then the amount for this submission should not be recorded as paid.
                            </br></br>
                            If the amount is recorded as paid it may be factored in future payment deductions. If there is no record of payment associated with <strong>this</strong> application but payment has been made (either externally or via another defunct application), this may be needed.
                            </br></br>
                            Otherwise, if the checkbox if left unchecked then the amount paid will be recorded as 0 and will not affect future payments.
                            </alert>
                        <div class="col-sm-12">
                            <div class="row mb-3">
                                <div class="row">
                                    <div class="col-sm-3">
                                        <label class="form-label float-start"  for="Name">Bypass Payment Reason</label>
                                    </div>
                                    <div class="col-sm-9">
                                        <textarea name="bypass_payment_reason" class="form-control" style="width:70%;" v-model="bypass_payment_reason"></textarea>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <div class="col-sm-12">
                            <div class="row mb-3">
                                <div class="row">
                                    <div class="col-sm-6">
                                        <label class="form-label float-start"  for="Name">Record amount as paid (for potential future deductions)</label>
                                    </div>
                                    <div class="col-sm-6">
                                        <input type="checkbox" v-model="record_amount_as_paid" />
                                    </div>
                                </div>
                            </div>
                        </div>
                    </form>
                </div>
            </div>
        </modal>
    </div>
</template>

<script>
import $ from 'jquery'
import modal from '@vue-utils/bootstrap-modal.vue'
import alert from '@vue-utils/alert.vue'
import {helpers,api_endpoints} from "@/utils/hooks.js"
import http from "@/utils/fetch";
export default {
    name:'Bypass-Payment',
    emits: [
        'refreshFromResponse',
    ],
    components:{
        modal,
        alert
    },
    data:function () {
        let vm = this;
        return {
            isModalOpen:false,
            form:null,
            proposal_id: Number,
            invoice_ref: String,
            submitting: false,
            validation_form: null,
            errors: false,
            errorString: '',
            success:false,
            bypass_payment_reason: '',
            record_amount_as_paid: false,
        }
    },
    computed: {
        showError: function() {
            var vm = this;
            return vm.errors;
        },
        title: function(){
            return 'Bypass Application Payment for Proposal ' + this.proposal_id;
        }
    },
    methods:{
        ok:function () {
            let vm =this;
            if($(vm.form).valid()){
                vm.sendData();
            }
        },
        cancel:function () {
            this.close()
        },
        close:function () {
            this.isModalOpen = false;
            this.errors = false;
            $('.has-error').removeClass('has-error');
            this.validation_form.resetForm();
        },
        sendData:function(){
            let vm = this;
            vm.errors = false;
            let data = {
                'bypass_payment_reason': vm.bypass_payment_reason,
                'record_amount_as_paid': vm.record_amount_as_paid,
                'invoice_ref': vm.invoice_ref
            };

            vm.submitting = true;

            http.post(
                helpers.add_endpoint_json(
                    api_endpoints.proposal,
                    vm.proposal_id + '/bypass_payment'
                ),
                data
            ).then((response) => {
                vm.submitting = false;
                vm.close();
                swal(
                    'Bypass Payment',
                    'Payment of this application will be bypassed. The invoice will be voided and the application forwarded for final approval.',
                    'success'
                );
                vm.bypass_payment_reason = "";
                vm.record_amount_as_paid = false;
                vm.$emit('refreshFromResponse', response);
            }, (error) => {
                vm.errors = true;
                vm.submitting = false;
                vm.errorString = helpers.apiVueResourceError(error);
            });
        },
        addFormValidations: function() {
            let vm = this;
            vm.validation_form = $(vm.form).validate({
                rules: {
                    bypass_payment_reason:"required",
                },
                messages: {
                    bypass_payment_reason:"Field is required",
                },
                showErrors: function(errorMap, errorList) {
                    helpers.showValidationErrors.call(
                        this,
                        errorMap,
                        errorList
                    );
                },
            });
       },
   },
   mounted:function () {
        let vm =this;
        vm.form = document.forms.bypassForm;
        vm.addFormValidations();
   }
}
</script>