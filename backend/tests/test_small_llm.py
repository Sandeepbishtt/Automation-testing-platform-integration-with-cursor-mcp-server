from transformers import pipeline
gen = pipeline('text-generation', model='distilgpt2')  # tiny model; CPU OK
prompt = "Write a Playwright test that clicks the Add to Cart button and asserts cart count increases."
res = gen(prompt, max_length=120, do_sample=False)
print(res[0]['generated_text'])
