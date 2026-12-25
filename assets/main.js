(function(){
  var toggle=document.querySelector('.nav-toggle');
  var links=document.querySelector('.nav-links');
  if(toggle&&links){
    toggle.addEventListener('click',function(){
      var open=links.classList.toggle('open');
      toggle.setAttribute('aria-expanded',open?'true':'false');
    });
  }
  var form=document.getElementById('inquiry-form');
  if(form){
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var fd=new FormData(form);
      var name=String(fd.get('name')||'').trim();
      var service=String(fd.get('service')||'').trim();
      var budget=String(fd.get('budget')||'').trim();
      var detail=String(fd.get('detail')||'').trim();
      var subject='[服务咨询] '+service+' - '+name;
      var body='姓名/称呼：'+name+'\n意向服务：'+service+'\n预算范围：'+budget+'\n需求描述：\n'+detail;
      var url='mailto:a736348762@163.com?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(body);
      document.getElementById('form-status').textContent='正在打开邮件客户端，如未自动打开请直接发送邮件至 a736348762@163.com';
      window.location.href=url;
    });
  }
})();
