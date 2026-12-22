## Code change
```diff
@@ -39,14 +39,15 @@ MODULES_TO_CHECK = [
 MODULES_NAMES = [m[1] for m in MODULES_TO_CHECK]
 
 
-@pytest.mark.primer_stdlib
+@pytest.mark.primer
 @pytest.mark.parametrize(
     ("test_module_location", "test_module_name"), MODULES_TO_CHECK, ids=MODULES_NAMES
 )
-def test_lib_module_no_crash(
+def test_primer_stdlib_no_crash(
     test_module_location: str, test_module_name: str, capsys: CaptureFixture
 ) -> None:
     """Test that pylint does not produces any crashes or fatal errors on stdlib modules"""
+    __tracebackhide__ = True  # pylint: disable=unused-variable
     os.chdir(test_module_location)
     with _patch_stdout(io.StringIO()):
         try:
```

### Comment C0412
The test is marked as primer_stdlib, but it's actually testing primer. It might be better to rename it to reflect its actual purpose.

### Comment C0416
This is the only place where we have a test for this.

### Comment C0411
Why is this needed?

### Comment C0418
You can remove these now given we have an explicit check earlier in the test function

### Comment C0413
The test function name `test_lib_module_no_crash` should be updated to `test_primer_stdlib_no_crash` to match the new test name. Additionally, the `@pytest.mark.primer_stdlib` decorator should be removed since it is no longer needed. The `__tracebackhide__` line can also be removed as it is unnecessary.

### Comment C0415
The function name has been changed from test_lib_module_no_crash to test_primer_stdlib_no_crash. This change seems to be correct as the function is now being used with the @pytest.mark.primer decorator. However, the comment above the function still refers to the old function name. It would be better to update the comment to match the new function name.

### Comment C0414
Remover the constant if no longer used

### Comment C0417
The test_primer_stdlib_no_crash function is testing the stdlib modules, so it should be named accordingly.

The test_lib_module_no_crash function is testing the modules in the lib directory, so it should be renamed to test_lib_module_no_crash.
The test_primer_stdlib_no_crash function is testing the modules in the primer directory, so it should be renamed to test_primer_module_no_crash.
The test_primer_stdlib_no_crash function is testing the modules in the primer directory

---

## Code change
```diff
@@ -871,6 +871,14 @@ class UIA(Window):
                                         states.add(controlTypes.STATE_CHECKED)
                 return states
 
+        def _get_presentationType(self):
+                presentationType=super(UIA,self).presentationType
+                # UIA NVDAObjects can only be considered content if UI Automation considers them both a control and content.
+                if presentationType==self.presType_content and not (self.UIAElement.cachedIsContentElement and self.UIAElement.cachedIsControlElement):
+                        presentationType=self.presType_layout
+                return presentationType 
+
+
         def correctAPIForRelation(self, obj, relation=None):
                 if obj and self.windowHandle != obj.windowHandle and not obj.UIAElement.cachedNativeWindowHandle:
                         # The target element is not the root element for the window, so don't change API class; i.e. always use UIA.
```

### Comment C0520
This code seems to be fine, but it's not clear what the purpose of the _get_presentationType method is. It seems to be overriding a method from the superclass, but it doesn't seem to be doing anything useful. It might be better to remove it if it's not doing anything useful.

### Comment C0524
I think this is a bit confusing, but I think we should have a `TypeSet` attribute for this.

### Comment C0519
E225 missing whitespace around operator

### Comment C0526
This seems like a hack to work around a bug in NVDA. It would be better to fix the bug in NVDA itself.

### Comment C0521
The variable `presentationType` should be initialized before being used in the `if` condition. It's good practice to initialize variables before using them to avoid any potential issues.

### Comment C0523
This code seems to be a part of a class method. It seems like it's trying to override the presentation type of a UIA object. However, the logic seems a bit unclear. It seems like it's trying to check if the UIA object is both a control and content, and if not, then it should be considered as a layout object. But the condition seems to be a bit complex and might be causing issues. It would be better to simplify the condition and make it more readable. Also, it would be good to add some comments to explain the logic behind this code. 

### Comment C0522
Does the use of `ToScalar` here produce acceptable codegen? In the SSE2 code paths, analyzing the x86 codegen revealed that `ConvertToUInt64` produced better codegen than `ToScalar`. I don't know if the arm64 JIT has a similar behavior.

### Comment C0525
This code is not clear. It seems to be trying to correct the API for a relation, but it's not clear what the relation is or what the API class is supposed to be. It's also not clear why it's checking if the window handle is not equal to the native window handle of the object. It seems like it's trying to determine if the object is a root element for the window, but it's not clear why it's checking if the cached native window handle is false. It would be helpful to have a more clear understanding of what this code is trying to accomplish.

---

## Code change
```diff
@@ -228,6 +228,7 @@ setup(
 		("libArm64/%s"%version, glob("libArm64/*.dll") + glob("libArm64/*.exe")),
 		("waves", glob("waves/*.wav")),
 		("images", glob("images/*.ico")),
+		("fonts", glob("fonts/*.ttf")),
 		("louis/tables",glob("louis/tables/*")),
 		("COMRegistrationFixes", glob("COMRegistrationFixes/*.reg")),
 		(".", glob("../miscDeps/python/*.dll")),
```

### Comment C0760
This is good to have, but not necessary if the fonts are not used in the project.

### Comment C0764
I think we should remove this line

### Comment C0759
I think this should be `fonts/*.ttf`

### Comment C0766
You can remove these now given we have an explicit check earlier in sassLoadCallback

### Comment C0761
Looks good, adding the "fonts" directory to the setup is a good addition.

### Comment C0763
This change seems to be adding a new directory to the list of directories to be copied. It's not clear why this is necessary or what the "fonts" directory contains. It might be a good idea to add a comment to explain the purpose of this change.

### Comment C0762
You're doing this just for printing? I'd prefer to change the output line not to include the password rather than doing this.

### Comment C0765
This is a good addition to the package. It will make sure that the font files are included in the package.

---

## Code change
```diff
@@ -17,10 +17,10 @@ from scapy.config import conf
 from scapy.base_classes import BasePacket,BasePacketList
 from scapy.utils import do_graph,hexdump,make_table,make_lined_table,make_tex_table,get_temp_file
 
-from scapy.consts import plt, MATPLOTLIB_INLINED, MATPLOTLIB_DEFAULT_PLOT_KARGS
+from scapy.extlib import plt, MATPLOTLIB_INLINED, MATPLOTLIB_DEFAULT_PLOT_KARGS
 from functools import reduce
 import scapy.modules.six as six
-from scapy.modules.six.moves import filter, range, zip
+from scapy.modules.six.moves import range, zip
 
 
 #############
```

### Comment C0164
The imports at the top of the file are not correct. The correct imports should be from scapy.extlib import plt, MATPLOTLIB_INLINED, MATPLOTLIB_DEFAULT_PLOT_KARGS. The scapy.extlib module does not exist in the standard scapy distribution. It seems like a custom module or a third-party library.

The imports from scapy.modules.six.moves are not necessary in Python 3.x. The six.moves module is used for Python 2/3 compatibility. In Python 3.x, you can use the built-in functions filter, range, and zip directly.
The imports from scapy.consts are not necessary in the current code. The constants plt, MATPLOTLIB_INLINED, and MATPLOTLIB_DEFAULT_PLOT_KARGS are not defined

### Comment C0168
I think we can remove this line

### Comment C0163
Why did you remove `filter`?

### Comment C0170
You can remove these now given we have an explicit check earlier in the code

### Comment C0165
The code changes look appropriate and do not have any mistakes. The changes are correctly implemented to improve the code.

### Comment C0167
You should import filter from scapy.modules.six.moves, not from functools. Also, you should import range and zip from scapy.modules.six.moves, not from functools. 

### Comment C0166
  so glad we have the smoketests running on locally now, this would take so much longer to debug

### Comment C0169
The imports are not in the correct order. The six module should be imported first, followed by the other modules.

The imports should be in the following order:
1. Standard library imports
2. Related third party imports
3. Local application/library specific imports
This is a good practice to follow for better readability and maintainability of the code.

---

## Code change
```diff
@@ -29,7 +29,8 @@ from pkg_resources import resource_stream
 def getScalarMetricWithTimeOfDayAnomalyParams(metricData,
                                               minVal=None,
                                               maxVal=None,
-                                              minResolution=None):
+                                              minResolution=None,
+                                              tmImplementation = "cpp"):
   """
     Return a dict that can be used to create an anomaly model via OPF's
     ModelFactory.
```

### Comment C0626
The tmImplementation parameter is not used in the function. It's a good idea to remove it from the function signature.

The function is not using the tmImplementation parameter. It's a good idea to remove it from the function body.

### Comment C0620
Why do we need this?

### Comment C0624
The new parameter 'tmImplementation' seems to be unused. It should be removed.

### Comment C0619
The function getScalarMetricWithTimeOfDayAnomalyParams adds a decorator parameter tmImplementation of type of str that defaults to 'cpp'. And string values have been added to initialize tmImplementation to 'cpp'.

### Comment C0627
You can add a default value for tmImplementation to avoid breaking change.

### Comment C0621
You can add a check for tmImplementation to ensure it's either "cpp" or "py"

### Comment C0623
I thought of using a single prop here, but all of the others were more verbose. WDYT?

### Comment C0622
The addition of the `tmImplementation` parameter seems unrelated to the function's purpose of returning a dict for creating an anomaly model. If this parameter is necessary for the function, it should be documented and explained why it is needed. Additionally, the parameter name could be more descriptive to clarify its purpose.

### Comment C0625
I think we should remove this, but I think it would be better to have a default value for `--` or `--`

---

## Code change
```diff
@@ -118,7 +118,8 @@ class NdIndexableMappingTest(ComparisonTestCase):
         data = [((0, 0.5), 'a'), ((1, 0.5), 'b')]
         ndmap = MultiDimensionalMapping(data, kdims=[self.dim1, self.dim2])
         redimmed = ndmap.redim(intdim='Integer')
-        self.assertEqual(redimmed.kdims, [Dimension('Integer'), Dimension('floatdim')])
+        self.assertEqual(redimmed.kdims, [Dimension('Integer', type=int),
+                                          Dimension('floatdim', type=float)])
 
     def test_idxmapping_add_dimension(self):
         ndmap = MultiDimensionalMapping(self.init_items_1D_list, kdims=[self.dim1])
```

### Comment C0374
The type should be specified in the Dimension constructor.

### Comment C0368
E127 continuation line over-indented for visual indent

### Comment C0372
The type parameter in Dimension is not necessary here, as it is already set in the constructor. So, you can remove it.

### Comment C0367
 In the original code, the assert statement about data types indicated string was expected. In the new code, it also is expected, but now an int and float type are also explicitly listed. This confirms what ends up being used as expected data type.  Actually, I was right and the test is needless. These datatypes are redundant to the already clearly specified data source types. The resulting object will use the data type expected based on your inital valid data values.

### Comment C0375
You can remove these now given we have an explicit check earlier in setUp

### Comment C0369
The type in the dimension should be consistent.

### Comment C0371
I don't think we are calling this method anywhere. Can you double-check? If indeed we are not we should probably remove it. If we remove this method then we don't ever need notifications updated in the background so we may as well remove the worker and call the service inline. What do you think @rhymes? I would rather wait until we need something at this point than add complexity we are not using.

### Comment C0370
The code change looks good. It adds type annotations to the Dimension objects which can help improve code readability and maintainability.

### Comment C0373
I think we should use `assert` instead of `assertEqual`

---

## Code change
```diff
@@ -600,11 +600,11 @@ class SABLRetinaHead(BaseDenseHead, BBoxTestMixin):
                 bbox_cls_pred.contiguous(),
                 bbox_reg_pred.contiguous()
             ]
-            bboxes, confids = self.bbox_coder.decode(
+            bboxes, confidences = self.bbox_coder.decode(
                 anchors.contiguous(), bbox_preds, max_shape=img_shape)
             mlvl_bboxes.append(bboxes)
             mlvl_scores.append(scores)
-            mlvl_confids.append(confids)
+            mlvl_confids.append(confidences)
         mlvl_bboxes = torch.cat(mlvl_bboxes)
         if rescale:
             mlvl_bboxes /= mlvl_bboxes.new_tensor(scale_factor)
```

### Comment C0723
The variable names are not descriptive. It's not clear what the variables are used for.

The code is not clear about the purpose of the decode function. It seems to be decoding the predictions into bounding boxes, but it's not clear what the inputs and outputs are.
The code is not clear about the purpose of the contiguous function. It seems to be checking if the tensors are contiguous, but it's not clear what the purpose of this is.
The code is not clear about the purpose of the new_tensor function. It seems to be creating a new tensor, but it's not clear what the purpose of this is.
The code is not clear about

### Comment C0717
`confidences` -> `confidences`

### Comment C0721
The variable name `confids` is not consistent with the variable name `confidences` used in the function call. It would be better to rename `confids` to `confidences` to maintain consistency.

### Comment C0716
 There are some functional changes incorporated into the provided code, involving changes in both function and style.  1. The get_bboxes() and get_bboxes_single() functions in the SABLRetinaHead class now return the bboxes, scores, and confidences rather the bboxes and scores, as in the original code.

### Comment C0724
You can remove these now given we have an explicit check earlier in the `_postprocess` method

### Comment C0718
The variable names are a bit confusing. 'confids' and 'confidences' are the same thing, so it might be better to use the same variable name throughout.

### Comment C0720
I simplified this file a bit because most of the models have moved. It looks like a corresponding script doesn't exist in the models repo yet, though. Might be nice to move this over at some point. Though I suppose if someone wants this, they can just find the old version of this file from a prior version, and copy it over when they need it...

### Comment C0719
The variable name `confids` should be changed to `confidences` for clarity and consistency. Additionally, the variable `mlvl_confids` should be changed to `mlvl_confidences` to match the updated variable name.

### Comment C0722
This is a bit unrelated to the PR.

---

## Code change
```diff
@@ -172,6 +172,19 @@ def define_environment_cls(pipeline_def):
     )
 
 
+def context_cls_inst(pipeline_def):
+    check.inst_param(pipeline_def, 'pipeline_def', PipelineDefinition)
+    pipeline_name = camelcase(pipeline_def.name)
+    return SystemNamedDict(
+        name='{pipeline_name}.Context'.format(pipeline_name=pipeline_name),
+        fields={
+            'context': define_maybe_optional_selector_field(
+                define_context_context_cls(pipeline_name, pipeline_def.context_definitions)
+            )
+        },
+    ).inst()
+
+
 def define_expectations_config_cls(name):
     check.str_param(name, 'name')
 
```

### Comment C0172
The context_cls_inst function seems to be creating a class for a context. It seems to be a good idea to have a review on this function. It seems to be creating a class for a context, but it's not clear what the purpose of this class is. It might be better to have a comment explaining what this class is for.

### Comment C0176
I think this is a bit weird. I think we should use `get_variant_NAME` instead of `get_variant_for_NAME`?

### Comment C0171
Why do we need this?

### Comment C0178
You can remove these now given we have an explicit check earlier in `define_context_context_cls`

```python
def define_context_context_cls(pipeline_name, context_defs):
    check.str_param(pipeline_name, 'pipeline_name')
    check.list_param(context_defs, 'context_defs', of_type=ContextDefinition)
    #...
    return SystemDict({
        #...
        'context': define_maybe_optional_selector_field(
            define_context_context_cls(pipeline_name, context_defs)
        )
    }).inst()
```
This function is now called from within `define_environment_cls` where the `context_cls_inst` is used. So, you can simply return the result of `define_context_context_cls` directly.

### Comment C0173
The `context_cls_inst` function seems to be missing a return statement at the end. It should return the `SystemNamedDict` instance that it creates. Adding a `return` statement at the end of the function will correct this issue.

### Comment C0175
The context_cls_inst function seems to be doing a lot of work. It might be better to break it down into smaller functions, each with a single responsibility. This would make the code easier to understand and test. 

### Comment C0174
Since key material is required to create a local-only client, this is theoretically redundant since self._key shouldn't be None. A user _could_ set self._key = None though, so I added this check just in case. It doesn't always make sense to account for the various ways users could interfere with the class though, so are "just in case" checks like this unnecessary entirely?

### Comment C0177
This is a good addition to the codebase. It provides a way to define a context class for a pipeline. The context class is used to define the context for a pipeline. The context is a dictionary that contains the data that the pipeline needs to execute. The context is defined by the pipeline definition. The context class is used to define the structure of the context. The context class is then used to create an instance of the context. This makes it easier to understand the structure of the context and the data that the pipeline needs to execute.

---

## Code change
```diff
@@ -28,6 +28,7 @@ import sys
 import termios
 from subprocess import CalledProcessError
 
+import molecule.validators as validators
 import prettytable
 import sh
 import vagrant
```

### Comment C0008
The import of molecule.validators is not used anywhere in the code. It's a good practice to remove unused imports.

### Comment C0002
Why do we need this?

### Comment C0006
This import is not used anywhere in the code. It's better to remove unused imports to keep the code clean and avoid confusion.

### Comment C0001
 This code change is to create a new validators module using molecule and prettytable classes. The import calls for both validators and prettytable have been included, the change is to import validators as an external class.

### Comment C0009
You can remove these now given we have an explicit check earlier in the `__init__` method

### Comment C0003
You can remove the import of molecule.validators as it's not used in the code.

### Comment C0005
always_retry in separate line

### Comment C0004
It's good practice to organize imports in a consistent manner. In this case, the import of `molecule.validators` is added in the middle of the imports. It would be better to group all third-party imports together and then have any custom or local imports. So, it would be better to move the `import molecule.validators as validators` line to be with the other third-party imports.

### Comment C0007
This is not needed.

---

## Code change
```diff
@@ -52,7 +52,8 @@ class IamPolicyTest(ForsetiTestCase):
             'serviceAccount:abc@def.gserviceaccount.com',
             'user:someone@somewhere.tld',
             'allUsers',
-            'user:anything'
+            'user:anything',
+            'allAuthenticatedUsers'
         ]
 
     # Test IamPolicyMember
```

### Comment C0801
This is a good test case, but it's missing a lot of test cases. It's missing tests for the following:
1. Testing for the correct number of IamPolicyMember objects.
2. Testing for the correct IamPolicyMember object attributes.
3. Testing for the correct IamPolicyMember object permissions.
4. Testing for the correct IamPolicyMember object members.
5. Testing for the correct IamPolicyMember object roles.
6. Testing for the correct IamPolicyMember object etag.
7. Testing for the correct IamPolicyMember object version.
8. Testing for the correct IamPolicyMember object auditConfigs.
9. Testing for the correct IamPolicyMember object auditConfigs service.
10. Testing for the correct IamPolicyMember object auditConfigs auditLogConfigs.
11. Testing for the correct IamPolicyMember object auditConfigs exemptedMembers.
12. Testing for the correct IamPolicyMember object auditConfigs exemptedMembers members.
13. Testing for the correct IamPolicyMember object auditConfigs exemptedMembers roles.
14. Testing for the correct IamPolicyMember object auditConfigs exemptedMembers etag.
15. Testing for the correct IamPolicyMember object auditConfig

### Comment C0795
Why is this needed?

### Comment C0799
The last item in the list seems to be missing a comma. It should be 'user:anything', 'allAuthenticatedUsers'

### Comment C0794
This code change adds the value 'allAuthenticatedUsers' to the existing list. This value was originally missing and needs to be added.

### Comment C0802
You can remove these now given we have an explicit check earlier in the `_test_iam_policy_binding` method

### Comment C0796
This seems to be a good addition to the list. It covers all authenticated users.

### Comment C0798
Surrounding space missing for operator =>.<br>Line is too long. [183/180]

### Comment C0797
The code change looks good, but it would be better to add a comment explaining the reason for adding 'allAuthenticatedUsers' to the list. This will help in understanding the purpose of this change in the future.

### Comment C0800
I think we should remove this.

---

## Code change
```diff
@@ -210,8 +210,9 @@ EXTS_ACCESS_COUNTS = textwrap.dedent("""\
             eventname,
             bucket,
             lower(CASE
-                WHEN cardinality(parts) > 2 THEN concat(element_at(parts, -2), '.', element_at(parts, -1))
-                WHEN cardinality(parts) = 2 THEN element_at(parts, -1)
+                WHEN cardinality(parts) > 2 AND lower(element_at(parts, -1)) = 'gz'
+                    THEN concat(element_at(parts, -2), '.', element_at(parts, -1))
+                WHEN cardinality(parts) >= 2 THEN element_at(parts, -1)
                 ELSE ''
                 END
             ) AS ext,
```

### Comment C0487
This is a bit hard to read, but it seems like it's trying to extract the extension from a string. It's a bit unclear what the 'gz' check is for, but it might be a typo.

### Comment C0491
I think this is a bit confusing, but I think it's better to have a `<%_name`?

### Comment C0486
Shouldn't this be `>= 2`?

### Comment C0493
You can simplify this logic by using the `any` function to check if the last part of the array is either 'gz' or 'json'.

### Comment C0488
This change looks good. It adds a condition to handle cases where the last element in the 'parts' array is 'gz'. This seems like a valid and necessary change to handle different scenarios.

### Comment C0490
The condition `cardinality(parts) > 2 AND lower(element_at(parts, -1)) = 'gz'` seems to be a bit complex. It might be better to split it into two conditions for better readability. Also, the `ELSE` clause is not necessary as it will return an empty string by default. 

### Comment C0489
Why don't we call `decompressFromBuffer()` instead of the code below? Looks doing the same thing.

### Comment C0492
This is a bit of a guess, but it seems like the logic is to take the last two elements of the parts array if the last element is 'gz', otherwise just take the last element. This could be simplified to just `parts[-1]` if that's the case.

Also, the `lower()` function is used to make the comparison case-insensitive. If the comparison should be case-sensitive, you can remove this function.

---

## Code change
```diff
@@ -1,9 +1,9 @@
 # -*- coding: UTF-8 -*-
-#appModules/explorer.py
-#A part of NonVisual Desktop Access (NVDA)
-#Copyright (C) 2006-2019 NV Access Limited, Joseph Lee, Łukasz Golonka
-#This file is covered by the GNU General Public License.
-#See the file COPYING for more details.
+# appModules/explorer.py
+# A part of NonVisual Desktop Access (NVDA)
+# Copyright (C) 2006-2019 NV Access Limited, Joseph Lee, Łukasz Golonka, Julien Cochuyt
+# This file is covered by the GNU General Public License.
+# See the file COPYING for more details.
 
 """App module for Windows Explorer (aka Windows shell and renamed to File Explorer in Windows 8).
 Provides workarounds for controls such as identifying Start button, notification area and others.
```

### Comment C0783
The author has added a new contributor, Julien Cochuyt, to the list of contributors. This is a good addition to the list as Julien is a new contributor and has made significant contributions to the project.

The code is already in a good state and doesn't need any major changes. However, it's always good to keep an eye on the codebase for any potential issues or improvements.

### Comment C0777
This should be `# appModules/explorer`

### Comment C0781
The copyright notice has been updated. It's good practice to include the names of all contributors who have made significant changes to the code. Julien Cochuyt is a new contributor, so it's good that they are included in the copyright notice.

### Comment C0776
 The difference between the old code and the new code is that the second code now contains Julien Cochuyt‘s name, while the old code is less original. This minor difference requires little attention. As for the copyright information, the only difference is that the old code contains the copyright information permitted by GNU Generalities Public License, while the new code contains username and user ID information covered by the copyright law.

### Comment C0784
This is a copyright notice, so no changes are required here.

### Comment C0778
It would be good to add a comment about the changes made by this module.

### Comment C0780
Can be reused/unified blah blah

### Comment C0779
The code changes look good. The only feedback would be to ensure consistency in the comments and formatting throughout the file.

### Comment C0782
This is the only one that is the case, but I think it's better to keep the old one.

---
